import os
import sys
from pathlib import Path

from dotenv import load_dotenv

if getattr(sys, "frozen", False):
    # Uruchomione jako spakowany .exe (PyInstaller) - .env i data/ szukamy obok pliku .exe,
    # a nie w tymczasowym katalogu, w którym PyInstaller rozpakowuje kod.
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

FTP_HOST = os.environ["FTP_HOST"]
FTP_USER = os.environ["FTP_USER"]
FTP_PASSWORD = os.environ["FTP_PASSWORD"]

PORTAL_BASE_URL = "https://www.insoft.com.pl"
PORTAL_USER = os.environ["PORTAL_USER"]
PORTAL_PASSWORD = os.environ["PORTAL_PASSWORD"]

SMTP_HOST = os.environ.get("SMTP_HOST", "")
SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
SMTP_ENCRYPTION = os.environ.get("SMTP_ENCRYPTION", "starttls").lower()  # none | starttls | ssl
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")
MAIL_FROM = os.environ.get("MAIL_FROM", SMTP_USER)

# Domyślna lista odbiorców z .env — używana tylko do zasilenia bazy przy pierwszym uruchomieniu.
# Później odbiorcami zarządza się komendami /mail-dodaj /mail-usun na Discordzie (patrz state.py).
MAIL_TO_DEFAULT = [a.strip() for a in os.environ.get("MAIL_TO", "").split(",") if a.strip()]

DISCORD_BOT_TOKEN = os.environ.get("DISCORD_BOT_TOKEN", "")
DISCORD_CHANNEL_ID = int(os.environ.get("DISCORD_CHANNEL_ID", "0") or 0)
DISCORD_GUILD_ID = int(os.environ.get("DISCORD_GUILD_ID", "0") or 0)

CHECK_INTERVAL_MINUTES = float(os.environ.get("CHECK_INTERVAL_MINUTES", "60"))

DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "state.sqlite3"
