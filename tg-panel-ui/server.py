from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib import request, parse, error
import base64
import json
import os
import mimetypes
import uuid
import threading
import asyncio
import sys
from datetime import datetime, timezone
from email.parser import BytesParser
from email import policy


ROOT = Path(__file__).resolve().parent
SECRET_FILE = ROOT.parent / "work" / "tg-panel-ui-secrets" / "bot.env"
STATE_FILE = ROOT / "panel-state.json"
DEFAULT_CHAT_ID = "-1003822848876"
DEFAULT_CHANNEL_URL = "https://web.telegram.org/a/#-1003822848876"
HOST = os.environ.get("PANEL_HOST", "127.0.0.1")
PORT = int(os.environ.get("PANEL_PORT", "4180"))
AUTH_USERNAME = os.environ.get("PANEL_USERNAME", "tgpanel")
AUTH_PASSWORD = os.environ.get("PANEL_PASSWORD", "tgpanel643138")


def load_secret_config():
    config = {}
    if SECRET_FILE.exists():
        for line in SECRET_FILE.read_text(encoding="utf-8-sig").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                key, value = line.split("=", 1)
                config[key.strip()] = value.strip()
    return config


def load_state():
    if not STATE_FILE.exists():
        return {"sentMessageCount": 0, "sentMessages": []}
    try:
        state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"sentMessageCount": 0, "sentMessages": []}
    state.setdefault("sentMessageCount", 0)
    state.setdefault("sentMessages", [])
    return state


def save_state(state):
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def get_telegram_settings():
    config = load_secret_config()
    return {
        "token": os.environ.get("TELEGRAM_BOT_TOKEN") or config.get("TELEGRAM_BOT_TOKEN"),
        "chat_id": os.environ.get("TELEGRAM_CHAT_ID") or config.get("TELEGRAM_CHAT_ID") or DEFAULT_CHAT_ID,
        "channel_url": os.environ.get("TELEGRAM_CHANNEL_URL") or config.get("TELEGRAM_CHANNEL_URL") or DEFAULT_CHANNEL_URL,
        "telethon_api_id": os.environ.get("TELETHON_API_ID") or config.get("TELETHON_API_ID"),
        "telethon_api_hash": os.environ.get("TELETHON_API_HASH") or config.get("TELETHON_API_HASH"),
        "telethon_channel": os.environ.get("TELETHON_CHANNEL") or config.get("TELETHON_CHANNEL") or config.get("TELEGRAM_CHAT_ID") or DEFAULT_CHAT_ID,
    }


def telegram_request(token, method, params=None, files=None):
    api_url = f"https://api.telegram.org/bot{token}/{method}"

    if files:
        boundary = "----KodKasam" + uuid.uuid4().hex
        body = bytearray()

        for key, value in (params or {}).items():
            body.extend(f"--{boundary}\r\n".encode("utf-8"))
            body.extend(f'Content-Disposition: form-data; name="{key}"\r\n\r\n'.encode("utf-8"))
            body.extend(str(value).encode("utf-8"))
            body.extend(b"\r\n")

        for field_name, file_info in files.items():
            filename = file_info["filename"]
            content = file_info["content"]
            content_type = file_info.get("content_type") or "application/octet-stream"
            body.extend(f"--{boundary}\r\n".encode("utf-8"))
            body.extend(
                f'Content-Disposition: form-data; name="{field_name}"; filename="{filename}"\r\n'.encode("utf-8")
            )
            body.extend(f"Content-Type: {content_type}\r\n\r\n".encode("utf-8"))
            body.extend(content)
            body.extend(b"\r\n")

        body.extend(f"--{boundary}--\r\n".encode("utf-8"))
        req = request.Request(api_url, data=bytes(body), method="POST")
        req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
    else:
        query = parse.urlencode(params or {}).encode("utf-8")
        req = request.Request(api_url, data=query if query else None, method="POST")

    with request.urlopen(req, timeout=60) as response:
        return json.loads(response.read().decode("utf-8"))


def parse_multipart_form(content_type, body_bytes):
    """Python 3.13 uyumlu multipart/form-data okuyucu. cgi modulu kullanmaz."""
    message_bytes = (
        f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode("utf-8")
        + body_bytes
    )
    message = BytesParser(policy=policy.default).parsebytes(message_bytes)
    fields = {}
    files = {}

    if not message.is_multipart():
        return fields, files

    for part in message.iter_parts():
        disposition = part.get("Content-Disposition", "")
        if "form-data" not in disposition:
            continue

        name = part.get_param("name", header="content-disposition")
        if not name:
            continue

        filename = part.get_filename()
        payload = part.get_payload(decode=True) or b""

        if filename:
            files[name] = {
                "filename": os.path.basename(filename),
                "content": payload,
                "content_type": part.get_content_type() or mimetypes.guess_type(filename)[0] or "application/octet-stream",
            }
        else:
            charset = part.get_content_charset() or "utf-8"
            fields[name] = payload.decode(charset, errors="replace")

    return fields, files


def pick_telegram_media_method(filename, content_type):
    guessed_type = content_type or mimetypes.guess_type(filename)[0] or "application/octet-stream"
    lower_name = filename.lower()
    if guessed_type == "image/gif" or lower_name.endswith(".gif"):
        return "sendAnimation", "animation", guessed_type
    if guessed_type.startswith("image/"):
        return "sendPhoto", "photo", guessed_type
    if guessed_type.startswith("video/"):
        return "sendVideo", "video", guessed_type
    return "sendDocument", "document", guessed_type



def record_sent_message(text, media_file, telegram_result=None):
    state = load_state()
    state["sentMessageCount"] = int(state.get("sentMessageCount", 0)) + 1
    result = telegram_result.get("result", {}) if isinstance(telegram_result, dict) else {}
    item = {
        "text": text[:120] if text else (media_file.get("filename") if media_file else "Medya gönderisi"),
        "date": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "views": "-",
        "forwards": "-",
        "type": "medya" if media_file else "metin",
        "messageId": result.get("message_id"),
    }
    messages = state.setdefault("sentMessages", [])
    messages.insert(0, item)
    state["sentMessages"] = messages[:50]
    save_state(state)


def local_recent_posts(limit=10):
    state = load_state()
    return state.get("sentMessages", [])[:limit]


def parse_telegram_entity(value):
    value = str(value or "").strip()
    if value.startswith("https://web.telegram.org/a/#"):
        return int(value.rsplit('#', 1)[-1])
    if value.startswith("-100"):
        return int(value)
    if value.startswith("https://t.me/"):
        return value.rstrip('/').rsplit('/', 1)[-1]
    return value


def format_telethon_date(dt):
    if not dt:
        return "-"
    try:
        local_dt = dt.astimezone()
    except Exception:
        local_dt = dt
    return local_dt.strftime("%d.%m.%Y %H:%M")


def telethon_media_type(msg):
    if getattr(msg, "photo", None):
        return "fotoğraf"
    if getattr(msg, "video", None):
        return "video"
    if getattr(msg, "gif", None):
        return "gif"
    if getattr(msg, "document", None):
        return "dosya"
    return "metin"


def get_recent_posts_via_telethon(limit=10):
    settings = get_telegram_settings()
    api_id = settings.get("telethon_api_id")
    api_hash = settings.get("telethon_api_hash")
    channel = settings.get("telethon_channel")

    if not api_id or not api_hash:
        return {
            "ok": True,
            "source": "local",
            "message": "Telethon API bilgileri yok. Panel kayıtları gösteriliyor.",
            "posts": local_recent_posts(limit),
        }

    try:
        from telethon import TelegramClient
    except Exception:
        return {
            "ok": True,
            "source": "local",
            "message": "Telethon kurulu değil. TELETHON-GIRIS-YAP.bat dosyasını çalıştırın.",
            "posts": local_recent_posts(limit),
        }

    async def fetch():
        session_path = str(ROOT / "kodkasam_session")
        client = TelegramClient(session_path, int(api_id), api_hash)
        await client.connect()
        try:
            if not await client.is_user_authorized():
                return {
                    "ok": True,
                    "source": "local",
                    "message": "Telethon oturumu açılmamış. Önce TELETHON-GIRIS-YAP.bat çalıştırın.",
                    "posts": local_recent_posts(limit),
                }
            entity = parse_telegram_entity(channel)
            messages = await client.get_messages(entity, limit=limit)
            posts = []
            for msg in messages:
                text = (msg.message or "").strip()
                posts.append({
                    "text": text[:120] if text else "Medya gönderisi",
                    "date": format_telethon_date(msg.date),
                    "views": getattr(msg, "views", None),
                    "forwards": getattr(msg, "forwards", None),
                    "type": telethon_media_type(msg),
                    "messageId": getattr(msg, "id", None),
                })
            return {"ok": True, "source": "telethon", "message": "Son gönderiler Telethon ile çekildi.", "posts": posts}
        finally:
            await client.disconnect()

    return asyncio.run(fetch())


def send_to_telegram(text, silent, media_file):
    settings = get_telegram_settings()
    token = settings["token"]
    chat_id = settings["chat_id"]
    if not token:
        raise RuntimeError("Bot token ayarı bulunamadı.")

    extra_result = None
    if media_file:
        method, field_name, content_type = pick_telegram_media_method(media_file["filename"], media_file["content_type"])
        params = {
            "chat_id": chat_id,
            "disable_notification": "true" if silent else "false",
        }
        if text:
            params["caption"] = text[:1024]
        result = telegram_request(token, method, params, {field_name: media_file})

        if text and len(text) > 1024 and result.get("ok"):
            extra_result = telegram_request(token, "sendMessage", {
                "chat_id": chat_id,
                "text": text[1024:],
                "disable_notification": "true" if silent else "false",
            })
    else:
        result = telegram_request(token, "sendMessage", {
            "chat_id": chat_id,
            "text": text,
            "disable_notification": "true" if silent else "false",
        })

    if result.get("ok"):
        record_sent_message(text, media_file, result)

    return result, extra_result


def run_scheduled_send(text, silent, media_file):
    try:
        send_to_telegram(text, silent, media_file)
        print("Zamanlanmış gönderi kanala gönderildi.")
    except Exception as exc:
        print("Zamanlanmış gönderi hatası:", exc)

def is_authenticated(headers):
    header = headers.get("Authorization", "")
    if not header.startswith("Basic "):
        return False
    try:
        decoded = base64.b64decode(header.split(" ", 1)[1]).decode("utf-8")
    except Exception:
        return False
    username, separator, password = decoded.partition(":")
    return bool(separator) and username == AUTH_USERNAME and password == AUTH_PASSWORD


class PanelHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def require_auth(self):
        if is_authenticated(self.headers):
            return True
        self.send_response(401)
        self.send_header("WWW-Authenticate", "Basic realm=\"TG Panel\"")
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write("Giris gerekli.".encode("utf-8"))
        return False

    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_HEAD(self):
        if not self.require_auth():
            return
        super().do_HEAD()

    def do_GET(self):
        if not self.require_auth():
            return

        api_path = self.path.split("?", 1)[0]
        if api_path == "/api/recent-posts":
            try:
                data = get_recent_posts_via_telethon(limit=10)
                self.send_json(200, data)
            except Exception as exc:
                self.send_json(200, {
                    "ok": True,
                    "source": "local",
                    "message": "Telethon verisi alınamadı. Panel kayıtları gösteriliyor.",
                    "detail": str(exc),
                    "posts": local_recent_posts(10),
                })
            return

        if api_path != "/api/channel-stats":
            super().do_GET()
            return

        settings = get_telegram_settings()
        token = settings["token"]
        chat_id = settings["chat_id"]
        if not token:
            self.send_json(500, {"ok": False, "message": "Bot token ayarı bulunamadı."})
            return

        try:
            count_result = telegram_request(token, "getChatMemberCount", {"chat_id": chat_id})
            chat_result = telegram_request(token, "getChat", {"chat_id": chat_id})
            bot_result = telegram_request(token, "getMe")
        except error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            self.send_json(exc.code, {"ok": False, "message": "Telegram kanal bilgilerini reddetti.", "detail": detail})
            return
        except Exception as exc:
            self.send_json(502, {"ok": False, "message": "Telegram'a bağlanılamadı.", "detail": str(exc)})
            return

        chat = chat_result.get("result", {}) if chat_result.get("ok") else {}
        bot = bot_result.get("result", {}) if bot_result.get("ok") else {}
        state = load_state()
        self.send_json(200, {
            "ok": bool(count_result.get("ok")),
            "subscriberCount": count_result.get("result"),
            "sentMessageCount": state.get("sentMessageCount", 0),
            "chatId": chat_id,
            "channelUrl": settings["channel_url"],
            "title": chat.get("title") or "Kodkasam",
            "username": chat.get("username"),
            "botOk": bool(bot_result.get("ok")),
            "botUsername": bot.get("username"),
        })

    def do_POST(self):
        if not self.require_auth():
            return

        if self.path != "/api/send-message":
            self.send_json(404, {"ok": False, "message": "Bu adres bulunamadı."})
            return

        content_type = self.headers.get("Content-Type", "")
        text = ""
        silent = False
        media_file = None
        scheduled_at = ""

        try:
            length = int(self.headers.get("Content-Length", "0"))
            body_bytes = self.rfile.read(length)

            if content_type.startswith("multipart/form-data"):
                fields, files = parse_multipart_form(content_type, body_bytes)
                text = str(fields.get("text", "")).strip()
                silent = str(fields.get("silent", "false")).lower() == "true"
                scheduled_at = str(fields.get("scheduled_at", "")).strip()

                media_candidate = files.get("media")
                if media_candidate and media_candidate.get("content"):
                    media_file = media_candidate
            else:
                payload = json.loads(body_bytes.decode("utf-8"))
                text = str(payload.get("text", "")).strip()
                silent = bool(payload.get("silent"))
                scheduled_at = str(payload.get("scheduled_at", "")).strip()
        except json.JSONDecodeError:
            self.send_json(400, {"ok": False, "message": "Mesaj verisi okunamadı."})
            return
        except Exception as exc:
            self.send_json(400, {"ok": False, "message": "Form/dosya verisi okunamadı.", "detail": str(exc)})
            return

        if not text and not media_file:
            self.send_json(400, {"ok": False, "message": "Mesaj veya medya seçmelisiniz."})
            return

        if scheduled_at:
            try:
                schedule_time = datetime.fromisoformat(scheduled_at)
                delay = (schedule_time - datetime.now()).total_seconds()
            except ValueError:
                self.send_json(400, {"ok": False, "message": "Zamanlama tarihi okunamadı."})
                return

            if delay <= 0:
                self.send_json(400, {"ok": False, "message": "Zamanlama ileri bir tarih/saat olmalı."})
                return

            timer = threading.Timer(delay, run_scheduled_send, args=(text, silent, media_file))
            timer.daemon = True
            timer.start()
            self.send_json(200, {
                "ok": True,
                "scheduled": True,
                "message": f"Gönderi {schedule_time.strftime('%d.%m.%Y %H:%M')} için zamanlandı. Sunucu açık kalmalı."
            })
            return

        try:
            result, extra_result = send_to_telegram(text, silent, media_file)
        except RuntimeError as exc:
            self.send_json(500, {"ok": False, "message": str(exc)})
            return
        except error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            self.send_json(exc.code, {"ok": False, "message": "Telegram gönderimi reddetti.", "detail": detail})
            return
        except Exception as exc:
            self.send_json(502, {"ok": False, "message": "Telegram'a bağlanılamadı.", "detail": str(exc)})
            return

        response_payload = {"ok": bool(result.get("ok")), "message": "Gönderi kanala gönderildi.", "result": result}
        if extra_result:
            response_payload["extraResult"] = extra_result
        self.send_json(200, response_payload)


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), PanelHandler)
    shown_host = "127.0.0.1" if HOST in ("0.0.0.0", "") else HOST
    print(f"TG Yönetim Paneli hazır: http://{shown_host}:{PORT}/")
    if HOST == "0.0.0.0":
        print("Yerel ağdaki diğer cihazlar bu bilgisayarın IP adresiyle bağlanabilir.")
    print("Panel girisi: kullanici adi tgpanel")
    print("Bu pencere açık kaldığı sürece bot mesaj gönderebilir ve gerçek verileri çekebilir.")
    server.serve_forever()
