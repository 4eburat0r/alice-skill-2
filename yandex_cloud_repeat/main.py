def handler(event, context):
    """
    Точка входа для облачной функции Яндекс Облака.
    """
    text = "Привет, я Повторюн. Скажи что-нибудь."

    request_data = event.get("request", {})
    utterance = request_data.get("original_utterance", "").strip()
    if utterance:
        text = utterance

    return {
        "version": event["version"],
        "session": event["session"],
        "response": {
            "text": text,
            "end_session": False,
        },
    }
