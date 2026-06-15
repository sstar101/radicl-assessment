import argparse
import sys
from contextlib import contextmanager
from typing import Generator, TextIO

from config import DEFAULT_OUTPUT, DEFAULT_PORT
from server import serve


@contextmanager
def open_sink(path: str) -> Generator[TextIO, None, None]:
    if path in ("-", ""):
        yield sys.stdout
    else:
        with open(path, "w", encoding="utf-8") as f:
            yield f


def main() -> None:
    parser = argparse.ArgumentParser(description="Log Normalizer Service")
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help=f"TCP port to listen on (default: {DEFAULT_PORT})",
    )
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT,
        help="Output sink: stdout (-) or file path (default: stdout)",
    )
    args = parser.parse_args()

    with open_sink(args.output) as sink:
        serve(args.port, sink)


if __name__ == "__main__":
    main()
