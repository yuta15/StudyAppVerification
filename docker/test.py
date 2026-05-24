import asyncio
import socket
import sys
import termios
import tty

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
CONTAINER_NAME = "nginx-test2"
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



def raw_socket(sock: object) -> object:
    return getattr(sock, "_sock", sock)


def get_sock(docker_client: docker.DockerClient, container_name: str):
    exec_id = docker_client.api.exec_create(
        container=container_name,
        cmd=SHELL_COMMAND,
        stdin=True,
        stdout=True,
        stderr=True,
        tty=True,
    )["Id"]
    return docker_client.api.exec_start(exec_id, tty=True, socket=True)


async def send(raw_sock: object) -> None:
    while True:
        ch = await asyncio.to_thread(sys.stdin.buffer.read, 1)
        if ch == b"\x04":
            raise Exception("Cancel")
        await asyncio.to_thread(raw_sock.sendall, ch)


async def receive_output(sock: object, timeout: float = 1.0) -> str:
    while True:
        data = await asyncio.to_thread(sock.recv, 4096)
        sys.stdout.write(data.decode(errors="ignore"))
        sys.stdout.flush()



async def main() -> None:
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)

    sock = get_sock(client, CONTAINER_NAME)
    raw_sock = raw_socket(sock)

    try:
        tty.setraw(fd)
        await asyncio.gather(
            send(raw_sock),
            receive_output(raw_sock),
        )
    except Exception:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
        exit
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


asyncio.run(main())