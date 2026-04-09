# Alice skill 2

В этой папке лежат оба задания из `Alisa_2.docx`.

## 1. Навык "Угадай город" для Render

- `flask_app.py` — webhook навыка Алисы.
- `city_data.py` — набор городов, подсказок и `image_id`.
- `requirements.txt` — зависимости для Render.
- `render.yaml` — конфигурация деплоя на Render.
- `test_skill.py` — локальные smoke-тесты.
- `test_request_*.json` — примеры запросов Алисы.

Для Render нужен git-источник: GitHub/GitLab/Bitbucket или публичный git-репозиторий. Локальную папку Render напрямую не деплоит.

Локальный запуск:

```powershell
python -m pip install -r requirements.txt
python flask_app.py
```

Проверка:

```powershell
python -m unittest test_skill.py
```

## 2. Функция "Повторюн" для Яндекс Облака

Код и локальный адаптер лежат в папке `yandex_cloud_repeat`.

Для публикации в Cloud Functions используй среду выполнения `python312` и точку входа `main.handler`.
