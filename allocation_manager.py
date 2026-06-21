class AllocationManager:
    """Deal with IP/port allocations for servers."""

    def __init__(self):
        self.allocations = {}

    def reserve(self, server_id: str, port: int):
        self.allocations[server_id] = port

    def get(self, server_id: str):
        return self.allocations.get(server_id)
