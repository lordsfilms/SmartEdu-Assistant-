import html
import json
import os
import time
import requests

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHANNEL_ID = os.environ["CHANNEL_ID"]
KEYS_FILE = "keys.json"
INTERVAL_SECONDS = 4 * 3600  # 4 часа


def main():
    if not os.path.exists(KEYS_FILE):
        print(f"Файл {KEYS_FILE} не найден.")
        return

    with open(KEYS_FILE, "r", encoding="utf-8") as f:
        keys = json.load(f)

    if not isinstance(keys, list) or len(keys) == 0:
        print("Список ключей в JSON пуст или имеет неверный формат.")
        return

    # Вычисляем индекс по кругу каждые 4 часа
    slot_index = int(time.time()) // INTERVAL_SECONDS
    item = keys[slot_index % len(keys)]

    title = html.escape(str(item.get("title", "VPN-сервер")))
    expires = html.escape(str(item.get("expires", "не указан")))
    raw_key = str(item.get("key", "")).strip()

    if not raw_key:
        print("У выбранного элемента пустое поле 'key'.")
        return

    safe_key = html.escape(raw_key)

    message_text = (
        f"🔐 <b>{title}</b>\n"
        f"📅 Срок действия: <b>{expires}</b>\n\n"
        f"<code>{safe_key}</code>\n\n"
        "⏱ Следующее обновление через 4 часа."
    )

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHANNEL_ID,
        "text": message_text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }

    response = requests.post(url, json=payload, timeout=20)
    response.raise_for_status()

    print(f"Опубликован ключ №{(slot_index % len(keys)) + 1} из {len(keys)}: {item.get('title')}")


if __name__ == "__main__":
    main()
    
