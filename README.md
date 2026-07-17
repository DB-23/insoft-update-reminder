# Insoft Update Reminder

Bot sprawdzający nowe wersje PC-Market, PC-POS, ScServer i ScServer dla kas NEXT
(FTP insoftu + strona partnerska) i wysyłający powiadomienia na Discorda i mailem.

## Konfiguracja

Uzupełnij plik `.env` (skopiuj z `.env.example` jeśli go nie masz):

- `FTP_*` — dane do `ftp.insoft.com.pl` (już uzupełnione)
- `PORTAL_*` — dane logowania do strefy partnerskiej insoft (już uzupełnione)
- `SMTP_HOST`, `SMTP_PORT` — serwer SMTP hostingu obsługującego skrzynkę `informator@alfasystem.lublin.pl`
- `MAIL_TO` — lista adresów odbiorców, oddzielona przecinkami
- `DISCORD_BOT_TOKEN`, `DISCORD_GUILD_ID`, `DISCORD_CHANNEL_ID` — patrz sekcja niżej
- `CHECK_INTERVAL_MINUTES` — domyślny interwał sprawdzania (można potem zmienić komendą `/interval` bez restartu)

## Uruchomienie lokalne (test)

```
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python main.py
```

## Komendy na Discordzie

- `/sprawdz` — wymusza natychmiastowe sprawdzenie wersji
- `/status` — pokazuje ostatnio znane wersje i aktualny interwał
- `/interval <minuty>` — zmienia interwał sprawdzania na żywo (zapisywane trwale w bazie)
- `/mail-lista` — pokazuje aktualną listę odbiorców powiadomień e-mail
- `/mail-dodaj <email>` — dodaje adres do listy odbiorców
- `/mail-usun <email>` — usuwa adres z listy odbiorców

Lista odbiorców jest trzymana w bazie (`data/state.sqlite3`), a `MAIL_TO` w `.env` służy
tylko jako wartość startowa przy pierwszym uruchomieniu.

## Wdrożenie na serwerze (Linux, systemd)

```
[Unit]
Description=Insoft Update Reminder Bot
After=network.target

[Service]
WorkingDirectory=/opt/insoft-update-reminder
ExecStart=/opt/insoft-update-reminder/.venv/bin/python main.py
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Zapisz jako `/etc/systemd/system/insoft-update-reminder.service`, potem:
`systemctl daemon-reload && systemctl enable --now insoft-update-reminder`

## Wdrożenie na Windows (serwer)

Użyj NSSM (`nssm install InsoftUpdateReminder`) wskazując `main.py` w `.venv\Scripts\python.exe`,
albo Harmonogramu Zadań z akcją uruchamianą przy starcie systemu.

## Dane i logi

Stan (ostatnio znane wersje, ustawiony interwał) trzymany jest w `data/state.sqlite3` —
katalog `data/` i plik `.env` nie powinny trafiać do repozytorium (patrz `.gitignore`).
