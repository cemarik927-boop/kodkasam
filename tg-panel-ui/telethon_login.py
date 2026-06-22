from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent
SECRET_FILE = ROOT.parent / "work" / "tg-panel-ui-secrets" / "bot.env"


def load_config():
    config = {}
    if SECRET_FILE.exists():
        for line in SECRET_FILE.read_text(encoding="utf-8-sig").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                key, value = line.split("=", 1)
                config[key.strip()] = value.strip()
    return config


def main():
    try:
        from telethon import TelegramClient
    except Exception:
        print("Telethon kurulu değil. Kuruluyor...")
        raise SystemExit("Komut satırında şunu çalıştırın: pip install telethon")

    config = load_config()
    api_id = os.environ.get("TELETHON_API_ID") or config.get("TELETHON_API_ID")
    api_hash = os.environ.get("TELETHON_API_HASH") or config.get("TELETHON_API_HASH")

    if not api_id or not api_hash or api_hash == "BURAYA_YENI_API_HASH_YAZ":
        print("TELETHON_API_ID ve TELETHON_API_HASH eksik.")
        print("work/tg-panel-ui-secrets/bot.env dosyasını açıp doldurun.")
        input("Çıkmak için Enter...")
        return

    client = TelegramClient(str(ROOT / "kodkasam_session"), int(api_id), api_hash)
    print("Telegram hesabına giriş başlıyor.")
    print("Telefon numaranı +90... veya +996... şeklinde yaz.")
    client.start()
    me = client.loop.run_until_complete(client.get_me())
    print("Giriş başarılı:", getattr(me, "first_name", "Telegram"))
    print("Session dosyası oluşturuldu: kodkasam_session.session")
    input("Çıkmak için Enter...")


if __name__ == "__main__":
    main()
