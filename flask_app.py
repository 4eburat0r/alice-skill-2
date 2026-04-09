import logging
import os
import random
from pathlib import Path

from flask import Flask, jsonify, request

from city_data import CITIES, CITY_VARIANTS


BASE_DIR = Path(__file__).resolve().parent
LOG_FILE = BASE_DIR / "alice_skill.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

session_storage = {}
START_OVER_COMMANDS = {"еще", "ещё", "да", "сыграем", "играть", "новый город"}
STOP_COMMANDS = {"нет", "не хочу", "хватит", "стоп", "выход", "завершить"}
HINT_COMMANDS = {"подсказка", "помоги", "помощь"}
GIVE_UP_COMMANDS = {"сдаюсь", "не знаю", "ответ"}


@app.get("/")
def healthcheck():
    return {
        "status": "ok",
        "message": "Alice city guessing skill is running. Use POST /post",
    }


@app.post("/post")
def main():
    req = request.get_json(force=True, silent=True)
    logger.info("Request: %r", req)

    if not isinstance(req, dict):
        return jsonify(
            {
                "version": "1.0",
                "response": {
                    "text": "Ожидался JSON-запрос.",
                    "end_session": True,
                },
            }
        ), 400

    response = {
        "session": req["session"],
        "version": req["version"],
        "response": {
            "end_session": False,
        },
    }
    handle_dialog(req, response)
    logger.info("Response: %r", response)
    return jsonify(response)


def handle_dialog(req, res):
    user_id = req["session"]["user_id"]
    session = session_storage.setdefault(
        user_id,
        {
            "first_name": None,
            "current_city": None,
            "attempts": 0,
            "hint_index": 0,
            "awaiting_continue": False,
        },
    )

    if req["session"]["new"]:
        res["response"]["text"] = "Привет! Давай сыграем в угадай город. Сначала назови своё имя."
        return

    if session["first_name"] is None:
        first_name = get_first_name(req)
        if first_name is None:
            res["response"]["text"] = "Не расслышала имя. Повтори, пожалуйста!"
            return

        session["first_name"] = first_name
        start_round(session, res, prefix=f"Приятно познакомиться, {first_name.title()}! ")
        return

    utterance = normalize_text(req["request"].get("original_utterance", ""))

    if session["awaiting_continue"]:
        if utterance in STOP_COMMANDS:
            res["response"]["text"] = (
                f"Спасибо за игру, {session['first_name'].title()}! Возвращайся, когда захочешь ещё один город."
            )
            res["response"]["end_session"] = True
            return

        if utterance in START_OVER_COMMANDS or not utterance:
            start_round(session, res)
            return

        res["response"]["text"] = "Скажи «ещё», чтобы получить новый город, или «хватит», чтобы завершить игру."
        res["response"]["buttons"] = continue_buttons()
        return

    guessed_city = get_city(req)
    current_city = session["current_city"]

    if current_city is None:
        start_round(session, res)
        return

    if utterance in STOP_COMMANDS:
        res["response"]["text"] = (
            f"Спасибо за игру, {session['first_name'].title()}! Возвращайся, когда захочешь ещё один город."
        )
        res["response"]["end_session"] = True
        return

    if utterance in HINT_COMMANDS:
        send_hint(session, res)
        return

    if utterance in GIVE_UP_COMMANDS:
        reveal_city(session, res)
        return

    if guessed_city is None:
        res["response"]["text"] = "Не расслышала город. Назови город, попроси подсказку или скажи «сдаюсь»."
        res["response"]["buttons"] = guess_buttons()
        attach_city_card(res, current_city, "Угадай город", "Посмотри на фото и попробуй угадать город.")
        return

    if guessed_city == current_city:
        session["awaiting_continue"] = True
        city_name = CITIES[current_city]["display_name"]
        res["response"]["text"] = f"Верно! Это {city_name}. Сыграем ещё?"
        res["response"]["buttons"] = continue_buttons()
        attach_city_card(res, current_city, "Правильный ответ", city_name)
        return

    session["attempts"] += 1
    if session["attempts"] >= 2:
        reveal_city(session, res, intro="Пока нет. ")
        return

    res["response"]["text"] = "Пока нет. Попробуй ещё раз или попроси подсказку."
    res["response"]["buttons"] = guess_buttons()
    attach_city_card(res, current_city, "Угадай город", "Это фото загадочного города.")


def start_round(session, res, prefix=""):
    city_key = random.choice(list(CITIES))
    session["current_city"] = city_key
    session["attempts"] = 0
    session["hint_index"] = 0
    session["awaiting_continue"] = False

    city = CITIES[city_key]
    res["response"]["text"] = (
        f"{prefix}Я загадала город. Посмотри на фото и попробуй угадать его."
    )
    res["response"]["buttons"] = guess_buttons()
    attach_city_card(res, city_key, "Угадай город", f"Подсказка появится по команде. Страна: {city['country']}.")


def send_hint(session, res):
    city_key = session["current_city"]
    city = CITIES[city_key]
    hints = city["hints"]
    hint_index = min(session["hint_index"], len(hints) - 1)
    session["hint_index"] += 1
    res["response"]["text"] = f"Подсказка: {hints[hint_index]}"
    res["response"]["buttons"] = guess_buttons()
    attach_city_card(res, city_key, "Подсказка", hints[hint_index])


def reveal_city(session, res, intro=""):
    city_key = session["current_city"]
    city_name = CITIES[city_key]["display_name"]
    session["awaiting_continue"] = True
    res["response"]["text"] = f"{intro}Это был город {city_name}. Хочешь ещё один?"
    res["response"]["buttons"] = continue_buttons()
    attach_city_card(res, city_key, "Ответ", city_name)


def attach_city_card(res, city_key, title, description):
    res["response"]["card"] = {
        "type": "BigImage",
        "image_id": random.choice(CITIES[city_key]["image_ids"]),
        "title": title,
        "description": description,
    }


def guess_buttons():
    return [
        {"title": "Подсказка", "hide": True},
        {"title": "Сдаюсь", "hide": True},
        {"title": "Хватит", "hide": True},
    ]


def continue_buttons():
    return [
        {"title": "Ещё", "hide": True},
        {"title": "Хватит", "hide": True},
    ]


def get_city(req):
    for entity in req["request"]["nlu"].get("entities", []):
        if entity.get("type") == "YANDEX.GEO":
            city = entity.get("value", {}).get("city")
            if city:
                return normalize_city(city)

    utterance = normalize_text(req["request"].get("original_utterance", ""))
    return normalize_city(utterance)


def get_first_name(req):
    for entity in req["request"]["nlu"].get("entities", []):
        if entity.get("type") == "YANDEX.FIO":
            first_name = entity.get("value", {}).get("first_name")
            if first_name:
                return first_name

    utterance = req["request"].get("original_utterance", "").strip()
    if utterance and " " not in utterance:
        return utterance
    return None


def normalize_city(city):
    normalized = normalize_text(city)
    for canonical_name, variants in CITY_VARIANTS.items():
        if normalized in variants:
            return canonical_name
    return None


def normalize_text(value):
    return " ".join(value.lower().replace("ё", "е").split())


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
