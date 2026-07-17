from dataclasses import dataclass
from typing import Optional

import requests
from bs4 import BeautifulSoup

AGGREGATE_LABELS = {"Zmiany wszystkie", "Nowości wszystkie", "Nowosci wszystkie"}


@dataclass
class PortalEntry:
    version: str
    title: str
    description: str
    url: str


class PortalLoginError(RuntimeError):
    pass


class PortalClient:
    def __init__(self, base_url: str, user: str, password: str):
        self.base_url = base_url.rstrip("/")
        self.user = user
        self.password = password
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "Mozilla/5.0 (insoft-update-bot)"})
        self._logged_in = False

    def login(self) -> None:
        resp = self.session.post(
            f"{self.base_url}/names.nsf?Login",
            data={
                "Username": self.user,
                "Password": self.password,
                "RedirectTo": "/Publik.nsf/ZmianyPCM?OpenView&Login",
            },
            timeout=30,
        )
        resp.raise_for_status()
        if "DomAuthSessId" not in self.session.cookies.get_dict():
            raise PortalLoginError("Logowanie do portalu insoft nie powiodło się")
        self._logged_in = True

    def _ensure_login(self) -> None:
        if not self._logged_in:
            self.login()

    def _parse_rows(self, html: str) -> list[tuple[Optional[str], PortalEntry]]:
        soup = BeautifulSoup(html, "html.parser")
        rows: list[tuple[Optional[str], PortalEntry]] = []
        category: Optional[str] = None

        for tr in soup.find_all("tr"):
            cat_font = tr.find("font", attrs={"color": "#ff8100"})
            if cat_font:
                category = cat_font.get_text(strip=True)
                continue

            links = [a for a in tr.find_all("a", href=True) if a.get_text(strip=True)]
            if len(links) < 2:
                continue

            version = links[0].get_text(strip=True)
            title = links[1].get_text(strip=True)
            description = links[2].get_text(strip=True) if len(links) >= 3 else title
            url = links[0]["href"]
            if not url.startswith("http"):
                url = f"{self.base_url}{url}"

            rows.append((category, PortalEntry(version=version, title=title, description=description, url=url)))

        return rows

    def get_zmiany_latest(self, category_name: str) -> Optional[PortalEntry]:
        self._ensure_login()
        resp = self.session.get(
            f"{self.base_url}/Publik.nsf/ZmianyPCM?OpenView&ExpandView&Count=100",
            timeout=30,
        )
        resp.raise_for_status()
        resp.encoding = "iso-8859-2"
        for category, entry in self._parse_rows(resp.text):
            if category == category_name and entry.version not in AGGREGATE_LABELS:
                return entry
        return None

    def get_wersje_entry(self, match_substr: str, exclude_substr: Optional[str] = None) -> Optional[PortalEntry]:
        self._ensure_login()
        resp = self.session.get(
            f"{self.base_url}/Publik.nsf/WersjeInstalPCM?OpenView&Count=200",
            timeout=30,
        )
        resp.raise_for_status()
        resp.encoding = "iso-8859-2"
        needle = match_substr.lower()
        exclude = exclude_substr.lower() if exclude_substr else None
        for _category, entry in self._parse_rows(resp.text):
            haystack = f"{entry.title} {entry.description}".lower()
            if needle in haystack and (not exclude or exclude not in haystack):
                return entry
        return None
