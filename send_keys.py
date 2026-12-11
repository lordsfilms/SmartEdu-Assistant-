import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
MAX_MESSAGE_LEN = 3800


def send_telegram_message(text: str, retries: int = 4) -> bool:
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

    for attempt in range(1, retries + 1):
        req = urllib.request.Request(url, data=data)
        try:
            with urllib.request.urlopen(req, timeout=20) as response:
                result = json.loads(response.read().decode("utf-8"))
                if result.get("ok"):
                    return True
                print("Ошибка Telegram API:", result)
                return False
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            print(f"HTTP ошибка Telegram ({e.code}): {body}")
            if e.code == 429 and attempt < retries:
                wait_sec = 3 * attempt
                print(f"Лимит запросов, жду {wait_sec} сек и повторяю...")
                time.sleep(wait_sec)
                continue
            return False
        except (urllib.error.URLError, TimeoutError, ConnectionResetError) as e:
            print(f"Сетевая ошибка (попытка {attempt}/{retries}): {e}")
            if attempt < retries:
                wait_sec = 2 * attempt
                print(f"Повтор через {wait_sec} сек...")
                time.sleep(wait_sec)
                continue
            return False
        except Exception as e:
            print(f"Неожиданная ошибка при отправке запроса: {e}")
            return False

    return False


def build_chunks(keys: list[str]) -> list[str]:
    header = "🔄 Обновление актуальных VPN-ключей!\n\n"
    chunks: list[str] = []
    current = header

    for i, key in enumerate(keys, 1):
        entry = f"🌍 Сервер #{i}:\n{key}\n\n"
        if len(entry) > MAX_MESSAGE_LEN:
            entry = entry[:MAX_MESSAGE_LEN]

        if len(current) + len(entry) > MAX_MESSAGE_LEN:
            chunks.append(current.strip())
            current = f"🔄 Продолжение списка ключей:\n\n{entry}"
        else:
            current += entry

    if current.strip():
        chunks.append(current.strip())

    return chunks


def main():
    if not os.path.exists("keys.txt"):
        print("Ошибка: файл keys.txt не найден в корне репозитория.")
        sys.exit(1)

    with open("keys.txt", "r", encoding="utf-8") as f:
        keys = [line.strip() for line in f if line.strip()]

    if not keys:
        print("Ошибка: файл keys.txt пуст.")
        sys.exit(1)

    chunks = build_chunks(keys)
    for idx, chunk in enumerate(chunks, 1):
        if not send_telegram_message(chunk):
            print(f"Не удалось отправить часть {idx} из {len(chunks)}.")
            sys.exit(1)
        print(f"Отправлена часть {idx} из {len(chunks)}.")
        if idx < len(chunks):
            time.sleep(1.5)

    print("Все ключи успешно отправлены в Telegram!")


if __name__ == "__main__":
    main()
