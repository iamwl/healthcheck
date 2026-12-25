"""Test TCP connectivity to a known service."""

import argparse
import socket
import time


def check_tcp(host, port, timeout=5):
    start = time.monotonic()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            elapsed = (time.monotonic() - start) * 1000
            return True, f"Connected to {host}:{port} in {elapsed:.0f} ms"
    except OSError as exc:
        return False, f"Cannot connect to {host}:{port}: {exc}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host")
    parser.add_argument("port", type=int)
    parser.add_argument("--timeout", type=float, default=5)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535 or args.timeout <= 0:
        parser.error("use a valid port and positive timeout")
    healthy, message = check_tcp(args.host, args.port, args.timeout)
    print(f"{'OK' if healthy else 'ALERT'}: {message}")
    return 0 if healthy else 1


if __name__ == "__main__":
    raise SystemExit(main())
