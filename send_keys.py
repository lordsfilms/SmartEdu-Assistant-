import glob
import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
OUTPUT_FILE = "vpn_keys.txt"

MAX_KEYS = 1500  # None — без ограничения количества ключей
ALLOWED_PREFIXES = (
    "vless://",
    "vmess://",
    "trojan://",
    "ss://",
    "ssr://",
    "hy2://",
    "hysteria2://",
    "tuic://",
    "wireguard://",
)  # Оставьте пустым кортежем (), чтобы брать любые непустые строки
EXCLUDE_KEYWORDS = ("expired", "invalid", "test", "example")


def collect_keys(source_files: list[str]) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()

    for path in source_files:
        if not os.path.exists(path):
            print(f"Предупреждение: файл {path} не найден, пропускаю.")
            continue

        with open(path, "r", encoding="utf-8", errors="replace") as f:
            for raw in f:
                line = raw.strip()
                if not line or line in seen:
                    continue

                lower_line = line.lower()
                if ALLOWED_PREFIXES and not lower_line.startswith(ALLOWED_PREFIXES):
                    continue

                if any(word.lower() in lower_line for word in EXCLUDE_KEYWORDS):
                    continue

                seen.add(line)
                result.append(line)

                if MAX_KEYS is not None and len(result) >= MAX_KEYS:
                    return result

    return result


def send_telegram_document(file_path: str, caption: str, retries: int = 4) -> bool:
    if not BOT_TOKEN or not CHAT_ID:
        print("Ошибка: не заданы BOT_TOKEN или CHAT_ID в переменных окружения.")
        return False

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendDocument"

    with open(file_path, "rb") as f:
        file_bytes = f.read()

    for attempt in range(1, retries + 1):
        boundary = f"----WebKitFormBoundary{uuid.uuid4().hex}"
        crlf = "\r\n"

        body_parts = [
            f"--{boundary}{crlf}".encode("utf-8"),
            f'Content-Disposition: form-data; name="chat_id"{crlf}{crlf}'.encode("utf-8"),
            f"{CHAT_ID}{crlf}".encode("utf-8"),
            f"--{boundary}{crlf}".encode("utf-8"),
            f'Content-Disposition: form-data; name="caption"{crlf}{crlf}'.encode("utf-8"),
            f"{caption}{crlf}".encode("utf-8"),
            f"--{boundary}{crlf}".encode("utf-8"),
            f'Content-Disposition: form-data; name="document"; filename="{os.path.basename(file_path)}"{crlf}'.encode("utf-8"),
            f"Content-Type: text/plain; charset=utf-8{crlf}{crlf}".encode("utf-8"),
            file_bytes,
            f"{crlf}--{boundary}--{crlf}".encode("utf-8"),
        ]
        payload = b"".join(body_parts)

        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        )

        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.loads(response.read().decode("utf-8"))
                if result.get("ok"):
                    return True
                print("Ошибка Telegram API:", result)
                return False
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            print(f"HTTP ошибка Telegram ({e.code}): {err_body}")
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
            print(f"Неожиданная ошибка при отправке файла: {e}")
            return False

    return False


def main():
    source_files = sorted(glob.glob("sources/*.txt"))
    if not source_files and os.path.exists("keys.txt"):
        source_files = ["keys.txt"]

    if not source_files:
        print("Ошибка: не найдены исходные файлы с ключами.")
        sys.exit(1)

    keys = collect_keys(source_files)
    if not keys:
        print("Ошибка: после сбора и фильтрации ключей не осталось.")
        sys.exit(1)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(keys) + "\n")

    caption = f"🔄 Обновление VPN-ключей (.txt)\n📊 Всего ключей: {len(keys)}"
    if not send_telegram_document(OUTPUT_FILE, caption):
        sys.exit(1)

    print(f"Файл {OUTPUT_FILE} ({len(keys)} ключей) успешно отправлен в Telegram!")


if __name__ == "__main__":
    main()
