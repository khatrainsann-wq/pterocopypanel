import shutil
from pathlib import Path
import datetime


class BackupManager:
    def __init__(self, backups_dir: str = 'backups'):
        self.backups_dir = Path(backups_dir)
        self.backups_dir.mkdir(parents=True, exist_ok=True)

    def backup_server(self, server_path: str):
        src = Path(server_path)
        name = src.name
        ts = datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
        dst = self.backups_dir / f"{name}-{ts}.zip"
        shutil.make_archive(str(dst.with_suffix('')), 'zip', root_dir=src)
        return str(dst)
