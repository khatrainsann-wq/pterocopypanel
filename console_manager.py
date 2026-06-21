class ConsoleManager:
    """Provide simple console capture/relay hooks for servers."""

    def __init__(self):
        self.buffers = {}

    def write(self, server_id: str, line: str):
        self.buffers.setdefault(server_id, []).append(line)

    def read(self, server_id: str, last_n: int = 100):
        return self.buffers.get(server_id, [])[-last_n:]
