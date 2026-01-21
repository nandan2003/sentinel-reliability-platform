import docker
import subprocess
import time

client = docker.from_env()

class DockerAdapter:
    @staticmethod
    def get_logs(container_name: str, tail: int = 50) -> str:
        try:
            container = client.containers.get(container_name)
            return container.logs(tail=tail).decode('utf-8')
        except Exception as e:
            return f"Error reading logs: {e}"

    @staticmethod
    def inject_file(container_name: str, local_path: str, remote_path: str):
        """Hot-swaps a file inside the container."""
        try:
            cmd = f"docker cp {local_path} {container_name}:{remote_path}"
            subprocess.check_call(cmd, shell=True)
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"Failed to inject patch: {e}")

    @staticmethod
    def restart_container(container_name: str):
        """Restarts the service to apply changes."""
        container = client.containers.get(container_name)
        container.restart()
        time.sleep(5) # Wait for Flask to boot
