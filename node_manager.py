class NodeManager:
    """Manage worker nodes (registration, health, tasks)."""

    def __init__(self):
        self.nodes = {}

    def register_node(self, node_id: str, info: dict):
        self.nodes[node_id] = info

    def list_nodes(self):
        return self.nodes
