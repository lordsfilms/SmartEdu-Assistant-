import os
import urllib.request
import urllib.parse
import json

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "Markdown",
        "disable_web_page_preview": True
    }
    data = urllib.parse.urlencode(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data)
    with urllib.request.urlopen(req) as response:
        return json.loads(response.read().decode("utf-8"))

def main():
    if not os.path.exists("keys.txt"):
        print("Файл keys.txt не найден!")
        return

    with open("keys.txt", "r", encoding="utf-8") as f:
        keys = [line.strip() for line in f if line.strip()]

    if not keys:
        print("Список ключей пуст.")
        return

    message = "🔄 **Обновление актуальных VPN-ключей!**\n_(Нажмите на ключ, чтобы скопировать)_\n\n"
    for i, key in enumerate(keys, 1):
        message += f"🌍 **Сервер #{i}:**\n`{key}`\n\n"

    result = send_telegram_message(message)
    if result.get("ok"):
        print("Сообщение успешно отправлено в Telegram!")
    else:
        print("Ошибка отправки:", result)

if __name__ == "__main__":
    main()
    
