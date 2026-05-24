import asyncio
import tty
import os
import sys
import termios

import socket

import docker
from docker.models.containers import Container


client = docker.from_env()
IMAGE_NAME = "sasenomura/nginx:latest"
CONTAINER_NAME = "nginx-test3"
KEEP_ALIVE_COMMAND = ["/bin/bash", "-c", "while true; do sleep 3600; done"]
SHELL_COMMAND = ["/bin/bash", "-i"]


# # dockerfileを読み取る(これは優先度低め)
# # Imageからコンテナを起動
# # ログをとる
# # ログをストリームする
# # コンテナの状態をとる
# # コンテナを停止する
# # コンテナを削除する
# # コンテナ一覧をとる


def list_containers(docker_client: docker.DockerClient) -> list[Container]:
    return docker_client.containers.list(all=True)


def get_container(docker_client: docker.DockerClient, name: str) -> Container | None:
    try:
        return docker_client.containers.get(name)
    except docker.errors.NotFound:
        return None


def run_container(
    docker_client: docker.DockerClient, image_name: str, name: str
) -> Container:
    return docker_client.containers.run(
        image=image_name,
        command=KEEP_ALIVE_COMMAND,
        name=name,
        detach=True,
    )


def ensure_container_running(
    docker_client: docker.DockerClient, image_name: str, name: str
) -> Container:
    container = get_container(docker_client, name)
    if container is None:
        return run_container(docker_client, image_name, name)

    container.reload()
    if container.status != "running":
        container.start()
        container.reload()

    if container.status != "running":
        logs = container.logs(tail=20).decode(errors="ignore").strip()
        raise RuntimeError(
            f"Container {name!r} is {container.status}. Last logs:\n{logs}"
        )

    return container


def raw_socket(sock: object) -> object:
    return getattr(sock, "_sock", sock)


def get_sock(docker_client: docker.DockerClient, container_name: str):
    print("SHELL_COMMAND:", SHELL_COMMAND)
    exec_id = docker_client.api.exec_create(
        container=container_name,
        cmd=SHELL_COMMAND,
        stdin=True,
        stdout=True,
        stderr=True,
        tty=True,
    )["Id"]
    return docker_client.api.exec_start(exec_id, tty=True, socket=True)


async def send(sock: object, byte_cmd: bytes) -> None:
    while True:
        raw_sock = raw_socket(sock)
        await asyncio.to_thread(raw_sock.sendall(byte_cmd))


async def receive_output(sock: object, timeout: float = 1.0) -> str:
    raw_sock = raw_socket(sock)
    previous_timeout = (
        raw_sock.gettimeout() if hasattr(raw_sock, "gettimeout") else None
    )

    if hasattr(raw_sock, "settimeout"):
        raw_sock.settimeout(timeout)

    chunks = []
    try:
        while True:
            try:
                data = await asyncio.to_thread(raw_sock.recv(4096))
                print(b"".join(chunks).decode(errors="ignore"))
            except socket.timeout:
                break

            if not data:
                break

            chunks.append(data)
            if len(data) < 4096:
                break
    finally:
        if hasattr(raw_sock, "settimeout"):
            raw_sock.settimeout(previous_timeout)




run_container(client, "ubuntu:latest", name=CONTAINER_NAME)
# fd = sys.stdin.fileno()
# old = termios.tcgetattr(fd)

# async def main():
#     try:
#         tty.setraw(fd)
#         sock = get_sock(client, CONTAINER_NAME)
#         ch = sys.stdin.read(1)
#         if ch == "\x04":
#             termios.tcsetattr(fd, termios.TCSADRAIN, old)
#             return
#         await asyncio.gather(
#             send(sock, ch.encode()),
#             receive_output(sock)
#             )
        
#     finally:
#         termios.tcsetattr(fd, termios.TCSADRAIN, old)


# asyncio.run(main())