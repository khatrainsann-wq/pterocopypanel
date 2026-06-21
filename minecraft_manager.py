import os
import shutil
from pathlib import Path


class MinecraftManager:
    """Responsible for preparing server filesystem and startup scripts."""

    SERVER_TEMPLATE = {
        'server.properties': """
# Minecraft server properties (minimal template)
motd=Managed by PteroCopyPanel
enable-command-block=true
max-players=20
server-port={port}
""",
        'startup.sh': """
#!/bin/bash
cd "${SERVER_DIR}"
java -Xmx{ram}M -Xms{ram}M -jar {jar} nogui
""",
    }

    def __init__(self, base_path: str = 'uploads/servers'):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def create_server(self, uuid: str, owner: str, jar_filename: str, port: int = 25565, ram_mb: int = 1024):
        server_dir = self.base_path / uuid
        folders = ['logs', 'plugins', 'mods', 'world', 'backups']
        server_dir.mkdir(parents=True, exist_ok=True)
        for f in folders:
            (server_dir / f).mkdir(exist_ok=True)

        # install jar
        jar_src = Path(jar_filename)
        jar_dst = server_dir / 'server.jar'
        if jar_src.exists():
            shutil.copy(jar_src, jar_dst)

        # eula
        with open(server_dir / 'eula.txt', 'w') as fh:
            fh.write('eula=true\n')

        # server.properties
        props = self.SERVER_TEMPLATE['server.properties'].format(port=port)
        with open(server_dir / 'server.properties', 'w') as fh:
            fh.write(props)

        # startup
        startup = self.SERVER_TEMPLATE['startup.sh'].format(ram=ram_mb, jar='server.jar')
        startup_path = server_dir / 'startup.sh'
        with open(startup_path, 'w') as fh:
            fh.write(startup)
        startup_path.chmod(0o755)

        return str(server_dir)
