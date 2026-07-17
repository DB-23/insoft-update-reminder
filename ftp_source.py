import io
import re
from dataclasses import dataclass
from ftplib import FTP_TLS
from typing import Optional

VERSION_IN_NAME_RE = re.compile(r"(\d+)[_.](\d+)[_.](\d+)[_.](\d+)")
VERSION_IN_TEXT_RE = re.compile(r"(\d+)\.(\d+)\.(\d+)\.(\d+)")


@dataclass
class FtpVersionInfo:
    version: str
    file_name: str


class FtpClient:
    def __init__(self, host: str, user: str, password: str):
        self.host = host
        self.user = user
        self.password = password

    def _connect(self) -> FTP_TLS:
        ftp = FTP_TLS(self.host, timeout=30)
        ftp.login(self.user, self.password)
        ftp.prot_p()
        return ftp

    def get_current_version(self, ftp_dir: str) -> Optional[FtpVersionInfo]:
        ftp = self._connect()
        try:
            lines: list[str] = []
            ftp.retrlines(f"LIST {ftp_dir}", lines.append)

            version_files = []
            for line in lines:
                name = line.split(maxsplit=8)[-1]
                if re.match(r"wersja.*\.txt$", name, re.IGNORECASE):
                    version_files.append(name)

            if not version_files:
                return None

            file_name = sorted(version_files)[-1]

            match = VERSION_IN_NAME_RE.search(file_name)
            if match:
                return FtpVersionInfo(version=".".join(match.groups()), file_name=file_name)

            buf = io.BytesIO()
            ftp.retrbinary(f"RETR {ftp_dir}/{file_name}", buf.write)
            text = buf.getvalue().decode("cp1250", errors="replace")
            match = VERSION_IN_TEXT_RE.search(text)
            if match:
                return FtpVersionInfo(version=match.group(0), file_name=file_name)

            return None
        finally:
            ftp.quit()
