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

## Wdrożenie na Windows (serwer firmowy) — wersja spakowana (.exe), zalecane

Najprostsza droga: gotowy folder `InsoftUpdateReminder` (zbudowany przez PyInstaller) zawiera w sobie
Pythona i wszystkie biblioteki. Na serwerze **nie trzeba instalować Pythona ani nic przez pip** —
to właśnie rozwiązuje problemy z niekompatybilnymi wersjami Pythona/pakietów, na jakie trafiliśmy
przy podejściu z `pip install`.

### 1. Skopiuj folder na serwer

Skopiuj cały folder `InsoftUpdateReminder` (dostajesz go osobno, nie z `git clone` — jest w `.gitignore`,
bo to duży plik binarny, a nie kod źródłowy) np. do `C:\Apps\InsoftUpdateReminder`.

### 2. Dograj `.env`

Wrzuć plik `.env` (przekazany bezpiecznie, nie publicznym kanałem) obok pliku `InsoftUpdateReminder.exe`,
czyli: `C:\Apps\InsoftUpdateReminder\.env`.

### 3. Test uruchomienia ręcznego

```powershell
cd C:\Apps\InsoftUpdateReminder
.\InsoftUpdateReminder.exe
```

Poczekaj aż zobaczysz w konsoli `discord.gateway: ... has connected to Gateway`, sprawdź na Discordzie
komendą `/status`, zatrzymaj Ctrl+C.

### 4. Zainstaluj jako usługę Windows (NSSM) — żeby działał zawsze, nawet po restarcie serwera

1. Pobierz [NSSM](https://nssm.cc/download) (spakowany .zip, bez instalatora), rozpakuj np. do `C:\Apps\nssm`.
2. Zainstaluj usługę:

   ```powershell
   C:\Apps\nssm\win64\nssm.exe install InsoftUpdateReminder
   ```

   Otworzy się okienko konfiguracji — uzupełnij:
   - **Path**: `C:\Apps\InsoftUpdateReminder\InsoftUpdateReminder.exe`
   - **Startup directory**: `C:\Apps\InsoftUpdateReminder`
   - Zakładka **Details** → **Startup type**: `Automatic` (uruchomi się sam po restarcie serwera)
   - Zakładka **Exit actions** → **Restart Action**: `Restart application` (żeby wstawał sam po ewentualnym błędzie)

3. Uruchom usługę:

   ```powershell
   nssm start InsoftUpdateReminder
   ```

4. Sprawdzenie: `services.msc` → znajdź "InsoftUpdateReminder" → powinna mieć status "Running".

**Zarządzanie usługą:**

```powershell
nssm stop InsoftUpdateReminder      # zatrzymanie
nssm restart InsoftUpdateReminder   # restart (np. po podmianie plików)
nssm remove InsoftUpdateReminder    # odinstalowanie usługi
```

Logi domyślnie lecą na konsolę — jeśli chcesz je mieć w pliku, dodaj w NSSM w zakładce **I/O**
ścieżkę pliku dla **Output (stdout)** i **Error (stderr)**.

### Aktualizacja na serwerze

Podmień cały folder `InsoftUpdateReminder` na nowo zbudowaną wersję (zostaw/przenieś `.env` i `data/`),
potem `nssm restart InsoftUpdateReminder`.

### Budowanie pliku .exe (dla developera, po zmianie kodu)

```powershell
.venv\Scripts\pip install pyinstaller
.venv\Scripts\pyinstaller.exe --noconfirm --onedir --console --name InsoftUpdateReminder main.py
```

Wynik ląduje w `dist\InsoftUpdateReminder\` — cały ten folder kopiuje się na serwer (plus `.env`).

## Alternatywa: wdrożenie z Pythonem i pip

Jeśli wolisz mieć kod źródłowy bezpośrednio na serwerze (np. żeby łatwo robić `git pull`):

### 1. Skopiuj projekt na serwer

Najprościej: `git clone` repo z GitHuba do np. `C:\Apps\insoft-update-reminder`, a plik `.env` dograj
osobno (nie ma go w repo — przekaż bezpiecznie, nigdy publicznym kanałem).

### 2. Zainstaluj Pythona 3.11+

Z [python.org](https://www.python.org/downloads/) — zaznacz przy instalacji "Add python.exe to PATH".

### 3. Środowisko i zależności

```powershell
cd C:\Apps\insoft-update-reminder
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

### 4. Test uruchomienia ręcznego

```powershell
.venv\Scripts\python.exe main.py
```

### 5. Usługa Windows (NSSM)

Jak wyżej, ale **Path**: `...\.venv\Scripts\python.exe`, **Arguments**: `main.py`.

### Alternatywa bez NSSM: Harmonogram zadań (Task Scheduler)

Prostsze, ale bez automatycznego restartu po awarii procesu:

1. Otwórz **Harmonogram zadań** → **Utwórz zadanie** (nie "podstawowe zadanie").
2. **Ogólne**: zaznacz "Uruchom niezależnie od tego, czy użytkownik jest zalogowany" oraz "Uruchom z najwyższymi uprawnieniami".
3. **Wyzwalacze** → Nowy → "Podczas uruchamiania systemu".
4. **Akcje** → Nowa → Program/skrypt wskazujący na `.venv\Scripts\python.exe` (lub `InsoftUpdateReminder.exe` w wersji spakowanej), argumenty: `main.py` (pomiń dla wersji spakowanej), katalog startowy: folder projektu.
5. **Ustawienia** → odznacz "Zatrzymaj zadanie, jeśli działa dłużej niż..." (bot ma działać w nieskończoność).

### Aktualizacja kodu na serwerze

```powershell
nssm stop InsoftUpdateReminder
git pull
.venv\Scripts\pip install -r requirements.txt
nssm start InsoftUpdateReminder
```

## Uwagi sieciowe

Bot tylko *inicjuje* połączenia wychodzące (FTP/FTPS do insoftu, HTTPS do portalu, SMTP, WebSocket do Discorda) —
nie musi mieć żadnego otwartego portu przychodzącego. Jeśli firma ma restrykcyjny firewall wychodzący,
upewnij się, że dozwolone są połączenia wychodzące na porty: 21/990 (FTP), 443 (HTTPS/Discord), oraz port SMTP (587 w naszym przypadku).

## Dane i logi

Stan (ostatnio znane wersje, ustawiony interwał) trzymany jest w `data/state.sqlite3` —
katalog `data/` i plik `.env` nie powinny trafiać do repozytorium (patrz `.gitignore`).
