import docker
from pathlib import Path


class DockerManager:
    """Lightweight docker manager wrapper.

    This class expects the host to run Docker and the daemon to be reachable.
    """

    def __init__(self):
        try:
            self.client = docker.from_env()
        except Exception as e:
            print(f"Warning: Docker not available: {e}")
            self.client = None

    def create_minecraft_container(self, server_uuid: str, server_path: str, port: int, ram_mb: int):
        """Create a Docker container for a Minecraft server."""
        if not self.client:
            return None

        try:
            container = self.client.containers.run(
                'openjdk:11-jre',
                name=f'minecraft-{server_uuid}',
                detach=True,
                ports={'25565/tcp': port},
                volumes={server_path: {'bind': '/server', 'mode': 'rw'}},
                environment={
                    'JAVA_OPTS': f'-Xmx{ram_mb}M -Xms{ram_mb}M'
                },
                working_dir='/server',
                command=f'java -Xmx{ram_mb}M -Xms{ram_mb}M -jar server.jar nogui',
                stdin_open=True,
                tty=True,
            )
            return container.id
        except Exception as e:
            print(f"Error creating container: {e}")
            return None

    def get_container(self, container_id: str):
        """Get a container by ID."""
        if not self.client:
            return None
        try:
            return self.client.containers.get(container_id)
        except Exception:
            return None

    def start_container(self, container_id: str):
        """Start a container."""
        if not self.client:
            return False
        try:
            container = self.get_container(container_id)
            if container:
                container.start()
                return True
        except Exception as e:
            print(f"Error starting container: {e}")
        return False

    def stop_container(self, container_id: str):
        """Stop a container."""
        if not self.client:
            return False
        try:
            container = self.get_container(container_id)
            if container:
                container.stop()
                return True
        except Exception as e:
            print(f"Error stopping container: {e}")
        return False

    def remove_container(self, container_id: str, force: bool = False):
        """Remove a container."""
        if not self.client:
            return False
        try:
            container = self.get_container(container_id)
            if container:
                container.remove(force=force)
                return True
        except Exception as e:
            print(f"Error removing container: {e}")
        return False

    def get_container_logs(self, container_id: str, tail: int = 100):
        """Get container logs."""
        if not self.client:
            return []
        try:
            container = self.get_container(container_id)
            if container:
                logs = container.logs(tail=tail).decode('utf-8')
                return logs.split('\n')
        except Exception as e:
            print(f"Error getting logs: {e}")
        return []
