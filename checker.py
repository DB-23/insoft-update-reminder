import logging
from dataclasses import dataclass
from typing import Optional

import state
from ftp_source import FtpClient
from notify_email import send_update_email
from portal_source import PortalClient
from products import PRODUCTS, Product

log = logging.getLogger("checker")


@dataclass
class NewRelease:
    product: Product
    version: str
    changelog_text: Optional[str]
    changelog_url: Optional[str]


def _get_portal_entry(portal: PortalClient, product: Product):
    try:
        if product.portal_source == "zmiany":
            return portal.get_zmiany_latest(product.portal_category)
        return portal.get_wersje_entry(product.portal_match, product.portal_exclude)
    except Exception:
        log.exception("Nie udało się pobrać opisu zmian z portalu dla %s", product.name)
        return None


def check_all(ftp: FtpClient, portal: PortalClient) -> list[NewRelease]:
    new_releases: list[NewRelease] = []

    for product in PRODUCTS:
        try:
            ftp_info = ftp.get_current_version(product.ftp_dir)
        except Exception:
            log.exception("Błąd sprawdzania FTP dla %s", product.name)
            continue

        if not ftp_info:
            log.warning("Nie znaleziono pliku wersji na FTP dla %s", product.name)
            continue

        last_version = state.get_last_version(product.key)
        if last_version == ftp_info.version:
            continue

        is_first_run = last_version is None
        portal_entry = _get_portal_entry(portal, product)

        state.set_last_version(product.key, ftp_info.version)

        if is_first_run:
            # First time we see this product: record baseline, don't notify.
            log.info("Zapisano wersję początkową %s dla %s", ftp_info.version, product.name)
            continue

        new_releases.append(
            NewRelease(
                product=product,
                version=ftp_info.version,
                changelog_text=portal_entry.description if portal_entry else None,
                changelog_url=portal_entry.url if portal_entry else None,
            )
        )

    return new_releases


def notify(release: NewRelease, *, email: bool = True) -> None:
    if email:
        try:
            send_update_email(
                release.product.name,
                release.version,
                release.changelog_text,
                release.changelog_url,
            )
        except Exception:
            log.exception("Błąd wysyłki e-mail dla %s", release.product.name)
