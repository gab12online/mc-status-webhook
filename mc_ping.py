#!/usr/bin/env python3
"""mc-ping: query a Minecraft Java server status (Server List Ping), stdlib only."""
import argparse
import json
import socket
import struct
import sys
import time


def _pack_varint(value: int) -> bytes:
    out = b""
    value &= 0xFFFFFFFF
    while True:
        byte = value & 0x7F
        value >>= 7
        if value:
            out += struct.pack("B", byte | 0x80)
        else:
            return out + struct.pack("B", byte)


def _read_varint(sock: socket.socket) -> int:
    result = 0
    for shift in range(0, 35, 7):
        chunk = sock.recv(1)
        if not chunk:
            raise ConnectionError("connection closed while reading VarInt")
        byte = chunk[0]
        result |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return result
    raise ValueError("VarInt too long")


def _read_exact(sock: socket.socket, size: int) -> bytes:
    data = b""
    while len(data) < size:
        chunk = sock.recv(size - len(data))
        if not chunk:
            raise ConnectionError("connection closed early")
        data += chunk
    return data


def ping(host: str, port: int = 25565, timeout: float = 5.0) -> dict:
    """Return the server status dict plus a 'latency_ms' key."""
    with socket.create_connection((host, port), timeout=timeout) as sock:
        host_bytes = host.encode("utf-8")
        handshake = (
            _pack_varint(0x00)
            + _pack_varint(-1)  # protocol version: -1 = "just asking for status"
            + _pack_varint(len(host_bytes)) + host_bytes
            + struct.pack(">H", port)
            + _pack_varint(1)  # next state: status
        )
        sock.sendall(_pack_varint(len(handshake)) + handshake)
        sock.sendall(_pack_varint(1) + _pack_varint(0x00))  # status request

        _read_varint(sock)  # packet length
        if _read_varint(sock) != 0x00:
            raise ValueError("unexpected packet id for status response")
        json_len = _read_varint(sock)
        status = json.loads(_read_exact(sock, json_len).decode("utf-8"))

        payload = struct.pack(">q", int(time.time() * 1000))
        started = time.perf_counter()
        sock.sendall(_pack_varint(9) + _pack_varint(0x01) + payload)
        _read_varint(sock)
        _read_varint(sock)
        _read_exact(sock, 8)
        status["latency_ms"] = round((time.perf_counter() - started) * 1000, 1)
        return status


def _motd(description) -> str:
    if isinstance(description, str):
        return description
    text = description.get("text", "")
    for extra in description.get("extra", []):
        text += _motd(extra)
    return text


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Minecraft Java server status")
    parser.add_argument("host")
    parser.add_argument("port", nargs="?", type=int, default=25565)
    parser.add_argument("--json", action="store_true", help="print raw JSON")
    parser.add_argument("--timeout", type=float, default=5.0)
    args = parser.parse_args(argv)
    try:
        status = ping(args.host, args.port, args.timeout)
    except (OSError, ValueError) as exc:
        print(f"offline or unreachable: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(status, indent=2))
        return 0
    players = status.get("players", {})
    print(f"{args.host}:{args.port}  online  {status['latency_ms']} ms")
    print(f"version : {status.get('version', {}).get('name', '?')}")
    print(f"players : {players.get('online', '?')}/{players.get('max', '?')}")
    print(f"motd    : {_motd(status.get('description', ''))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
