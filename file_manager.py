from pathlib import Path
import os


class FileManager:
    def __init__(self, base_path='uploads'):
        self.base = Path(base_path)
        self.base.mkdir(parents=True, exist_ok=True)

    def save_uploaded(self, file_storage, dest_path):
        if isinstance(dest_path, str):
            dest_path = Path(dest_path)
        dest = self.base / dest_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        file_storage.save(str(dest))
        return str(dest)

    def list_files(self, server_path: str, folder: str = ''):
        """List files in a server folder."""
        path = Path(server_path) / folder
        if not path.exists() or not path.is_dir():
            return []
        try:
            items = []
            for item in path.iterdir():
                items.append({
                    'name': item.name,
                    'is_dir': item.is_dir(),
                    'size': item.stat().st_size if item.is_file() else 0,
                    'modified': item.stat().st_mtime,
                })
            return sorted(items, key=lambda x: (not x['is_dir'], x['name']))
        except Exception as e:
            print(f"Error listing files: {e}")
            return []

    def read_file(self, server_path: str, file_path: str, max_lines: int = 100):
        """Read file content (last N lines for logs)."""
        full_path = Path(server_path) / file_path
        if not full_path.exists() or full_path.is_dir():
            return None
        try:
            with open(full_path, 'r', errors='ignore') as f:
                content = f.read()
            lines = content.split('\n')
            return '\n'.join(lines[-max_lines:])
        except Exception as e:
            return f"Error reading file: {e}"

    def delete_file(self, server_path: str, file_path: str):
        """Delete a file (with safety checks)."""
        full_path = Path(server_path) / file_path
        if not full_path.exists():
            return False
        try:
            if full_path.is_file():
                full_path.unlink()
                return True
            elif full_path.is_dir():
                import shutil
                shutil.rmtree(full_path)
                return True
        except Exception as e:
            print(f"Error deleting: {e}")
        return False
