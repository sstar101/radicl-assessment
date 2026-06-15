import socket
import sys
import threading
from typing import TextIO

from detector import map_line
from utils import ParseError, serialize_record


def _read_lines(conn: socket.socket) -> list[str]:
    """Read all data from connection and split into lines."""
    chunks: list[bytes] = []
    while True:
        data = conn.recv(4096)
        if not data:
            break
        chunks.append(data)
    if not chunks:
        return []
    text = b"".join(chunks).decode("utf-8", errors="replace")
    return text.splitlines()


def handle_connection(conn: socket.socket, sink: TextIO) -> None:
    try:
        for line in _read_lines(conn):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                record = map_line(stripped)
                sink.write(serialize_record(record) + "\n")
                sink.flush()
            except ParseError as e:
                print(f"parse error: {e}", file=sys.stderr)
            except Exception as e:
                print(f"unexpected error: {e}", file=sys.stderr)
    finally:
        conn.close()


def serve(port: int, sink: TextIO) -> None:
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("0.0.0.0", port))
    server.listen(5)
    print(f"Listening on port {port}", file=sys.stderr)

    try:
        while True:
            conn, addr = server.accept()
            print(f"Connection from {addr}", file=sys.stderr)
            thread = threading.Thread(
                target=handle_connection,
                args=(conn, sink),
                daemon=True,
            )
            thread.start()
    except KeyboardInterrupt:
        print("Shutting down", file=sys.stderr)
    finally:
        server.close()
