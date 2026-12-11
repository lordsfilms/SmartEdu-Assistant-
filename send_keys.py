import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")


def send_telegram_message(text: str) -> bool:
    if not BOT_TOKEN or not CHAT_ID:
        print("Ошибка: не заданы BOT_TOKEN или CHAT_ID в переменных окружения.")
        return False

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "disable_web_page_preview": True,
    }
    data = urllib.parse.urlencode(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data)

    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            result = json.loads(response.read().decode("utf-8"))
            if result.get("ok"):
                print("Сообщение успешно отправлено в Telegram!")
                return True
            print("Ошибка Telegram API:", result)
            return False
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print(f"HTTP ошибка Telegram ({e.code}): {body}")
        return False
    except Exception as e:
        print(f"Ошибка при отправке запроса: {e}")
        return False


def main():
    if not os.path.exists("keys.txt"):
        print("Ошибка: файл keys.txt не найден в корне репозитория.")
        sys.exit(1)

    with open("keys.txt", "r", encoding="utf-8") as f:
        keys = [line.strip() for line in f if line.strip()]

    if not keys:
        print("Ошибка: файл keys.txt пуст.")
        sys.exit(1)

    lines = [
        "🔄 Обновление актуальных VPN-ключей!",
        "(Нажмите на ключ, чтобы скопировать)",
        "",
    ]
    for i, key in enumerate(keys, 1):
        lines.append(f"🌍 Сервер #{i}:")
        lines.append(key)
        lines.append("")

    message = "\n".join(lines).strip()
    if not send_telegram_message(message):
        sys.exit(1)


if __name__ == "__main__":
    main()
                     
