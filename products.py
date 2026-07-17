from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Product:
    key: str
    name: str
    ftp_dir: str
    portal_source: str  # "zmiany" or "wersje"
    portal_category: Optional[str] = None   # for "zmiany"
    portal_match: Optional[str] = None      # for "wersje"
    portal_exclude: Optional[str] = None    # for "wersje"


PRODUCTS = [
    Product(
        key="pcmarket",
        name="PC-Market",
        ftp_dir="download/PC-Market7/Wersja_aktualna",
        portal_source="zmiany",
        portal_category="PC-Market - Konsola Kupca",
    ),
    Product(
        key="pcpos",
        name="PC-POS",
        ftp_dir="download/PC-POS7/Wersja_aktualna",
        portal_source="zmiany",
        portal_category="PC-POS - Mini-Market - PC-Petrol - PC-Gastronom",
    ),
    Product(
        key="scserver",
        name="ScServer",
        ftp_dir="download/Scserver/Wersja_aktualna",
        portal_source="wersje",
        portal_match="Scserver - program do wymiany danych",
    ),
    Product(
        key="scserver_next",
        name="ScServer dla kas NEXT",
        ftp_dir="download/Scserver_dla_Next_mPOS/Wersja_aktualna",
        portal_source="wersje",
        portal_match="Novitus Next",
    ),
]
