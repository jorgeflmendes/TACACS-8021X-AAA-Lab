#!/usr/bin/env python3
"""Minimal TACACS+ server for the GNS3 topology."""

import argparse
import hashlib
import os
import socket
import struct
import threading
import time

T_AUTHEN = 1
T_AUTHOR = 2
T_ACCT = 3

S_PASS = 1
S_FAIL = 2
S_GETUSER = 4
S_GETPASS = 5

A_PASS_ADD = 1
A_FAIL = 16
A_ERROR = 17

ACCT_SUCCESS = 1
MAX_PACKET_LENGTH = 65535

# Accounts are populated from the container environment.
USERS = {
    "gns3": {
        "password": os.environ.get("TACACS_GNS3_PASSWORD", ""),
        "priv": "15",
        "permit": "all"
    },
    "readonly": {
        "password": os.environ.get("TACACS_READONLY_PASSWORD", ""),
        "priv": "1",
        "permit": "show"
    },
}

def xor_crypt(data: bytes, session_id: int, key: str, version: int, seq_no: int) -> bytes:
    """Apply the TACACS+ MD5 padding stream."""
    if not key:
        return data

    sid = struct.pack("!I", session_id)
    seed = sid + key.encode() + bytes([version, seq_no])

    pad = b""
    last = b""
    while len(pad) < len(data):
        last = hashlib.md5(seed + last).digest()
        pad += last

    return bytes(a ^ b for a, b in zip(data, pad))

def read_exact(sock: socket.socket, n: int) -> bytes:
    """Read exactly n bytes from a socket."""
    data = b""
    while len(data) < n:
        part = sock.recv(n - len(data))
        if not part:
            raise ConnectionError("Connection closed prematurely by peer")
        data += part
    return data

def recv_packet(sock: socket.socket, key: str) -> tuple:
    header = read_exact(sock, 12)
    version, typ, seq, flags, sid, length = struct.unpack("!BBBBII", header)
    if length > MAX_PACKET_LENGTH:
        raise ValueError(f"TACACS+ body length {length} exceeds {MAX_PACKET_LENGTH}")

    enc_body = read_exact(sock, length)

    if flags & 0x01:
        body = enc_body
    else:
        body = xor_crypt(enc_body, sid, key, version, seq)

    return version, typ, seq, flags, sid, length, body

def send_packet(sock: socket.socket, req: tuple, body: bytes, key: str) -> None:
    version, typ, seq, flags, sid, _ = req
    seq += 1

    enc = body if flags & 0x01 else xor_crypt(body, sid, key, version, seq)
    header = struct.pack("!BBBBII", version, typ, seq, flags, sid, len(body))

    sock.sendall(header + enc)

def auth_reply(status: int, msg: str = "") -> bytes:
    msg_b = msg.encode()
    return struct.pack("!BBHH", status, 0, len(msg_b), 0) + msg_b

def author_reply(status: int, args: list = None, msg: str = "") -> bytes:
    args = args or []
    msg_b = msg.encode()
    arg_b = [a.encode() for a in args]
    lens = bytes([len(a) for a in arg_b])
    return struct.pack("!BBHH", status, len(arg_b), len(msg_b), 0) + lens + msg_b + b"".join(arg_b)

def acct_reply(status: int = ACCT_SUCCESS, msg: str = "OK") -> bytes:
    msg_b = msg.encode()
    return struct.pack("!HHB", len(msg_b), 0, status) + msg_b

def acct_line(kind: str, user: str, args: list) -> str:
    ts = int(time.time())
    pairs = " ".join(args)
    return f"{ts}\t{kind}\tuser={user}\t{pairs}\n"

def valid_credentials(user: str, password: str) -> bool:
    """Return false when an account has no configured password."""
    configured_password = USERS.get(user, {}).get("password")
    return bool(configured_password) and configured_password == password

# --- Request Handlers ---

def parse_author_request(body: bytes) -> dict:
    """Parse and validate an RFC 8907 authorization request body."""
    if len(body) < 8:
        raise ValueError("authorization request is shorter than its fixed header")

    (
        authen_method,
        priv_lvl,
        authen_type,
        authen_service,
        user_len,
        port_len,
        rem_addr_len,
        arg_cnt,
    ) = struct.unpack("!BBBBBBBB", body[:8])

    lengths_end = 8 + arg_cnt
    if len(body) < lengths_end:
        raise ValueError("authorization request is missing argument lengths")

    arg_lens = body[8:lengths_end]
    expected_length = lengths_end + user_len + port_len + rem_addr_len + sum(arg_lens)
    if len(body) != expected_length:
        raise ValueError(
            f"authorization request length mismatch: expected {expected_length}, got {len(body)}"
        )

    offset = lengths_end
    user = body[offset:offset + user_len].decode(errors="ignore")
    offset += user_len
    port = body[offset:offset + port_len].decode(errors="ignore")
    offset += port_len
    rem_addr = body[offset:offset + rem_addr_len].decode(errors="ignore")
    offset += rem_addr_len

    args = []
    for arg_len in arg_lens:
        args.append(body[offset:offset + arg_len].decode(errors="ignore"))
        offset += arg_len

    return {
        "authen_method": authen_method,
        "priv_lvl": priv_lvl,
        "authen_type": authen_type,
        "authen_service": authen_service,
        "user": user,
        "port": port,
        "rem_addr": rem_addr,
        "args": args,
    }

def handle_auth(sock: socket.socket, req: tuple, body: bytes, key: str) -> None:
    user = ""
    password = ""

    send_packet(sock, req, auth_reply(S_GETUSER, "Username:"), key)

    version, typ, seq, flags, sid, length, body = recv_packet(sock, key)
    if len(body) >= 5:
        ulen, dlen, _ = struct.unpack("!HHB", body[:5])
        user = body[5:5 + ulen].decode(errors="ignore")

    req = (version, typ, seq, flags, sid, length)

    send_packet(sock, req, auth_reply(S_GETPASS, "Password:"), key)

    version, typ, seq, flags, sid, length, body = recv_packet(sock, key)
    if len(body) >= 5:
        plen, dlen, _ = struct.unpack("!HHB", body[:5])
        password = body[5:5 + plen].decode(errors="ignore")

    req = (version, typ, seq, flags, sid, length)

    ok = valid_credentials(user, password)
    send_packet(sock, req, auth_reply(S_PASS if ok else S_FAIL, "OK" if ok else "FAIL"), key)

def handle_author(sock: socket.socket, req: tuple, body: bytes, key: str) -> None:
    try:
        request = parse_author_request(body)
    except ValueError as exc:
        print(f"malformed authorization request: {exc}")
        send_packet(sock, req, author_reply(A_ERROR, [], "Malformed authorization request"), key)
        return

    user = request["user"]
    args = request["args"]

    print(f"author request user={user!r} priv_lvl={request['priv_lvl']} args={args}")

    if user not in USERS:
        send_packet(sock, req, author_reply(A_FAIL, [], "User not found"), key)
        return

    u = USERS[user]
    resp_args = []

    if "service=shell" in args:
        resp_args.append("service=shell")
        resp_args.append(f"priv-lvl={u['priv']}")

        cmd = next((a.split("=")[1] for a in args if a.startswith("cmd=")), "")
        if cmd and u["permit"] != "all":
            if not cmd.startswith(u["permit"]):
                send_packet(sock, req, author_reply(A_FAIL, [], "Command denied"), key)
                return

        send_packet(sock, req, author_reply(A_PASS_ADD, resp_args, "authorized"), key)
    else:
        send_packet(sock, req, author_reply(A_FAIL, [], "Service not supported"), key)

def handle_acct(sock: socket.socket, req: tuple, body: bytes, key: str, acct_log: str) -> None:
    if len(body) < 9:
        return

    flags, authen_meth, priv_lvl, authen_type, authen_service, user_len, port_len, rem_addr_len, arg_cnt = struct.unpack("!BBBBBBBBB", body[:9])
    arg_lens = body[9:9 + arg_cnt]

    offset = 9 + arg_cnt
    user = body[offset:offset + user_len].decode(errors="ignore")
    offset += user_len + port_len + rem_addr_len

    args = []
    for ln in arg_lens:
        args.append(body[offset:offset + ln].decode(errors="ignore"))
        offset += ln

    kind = "start" if flags == 2 else "stop" if flags == 4 else "update"
    line = acct_line(kind, user, args)

    print(f"acct request flags={flags} user={user!r} args={args}")

    try:
        with open(acct_log, "a") as f:
            f.write(line)
    except Exception as e:
        print(f"failed to write acct log: {e}")

    send_packet(sock, req, acct_reply(), key)

def handle_client(sock: socket.socket, key: str, acct_log: str) -> None:
    """Handle a single client connection."""
    try:
        while True:
            try:
                version, typ, seq, flags, sid, length, body = recv_packet(sock, key)
            except ConnectionError:
                break

            req = (version, typ, seq, flags, sid, length)

            if typ == T_AUTHEN:
                handle_auth(sock, req, body, key)
            elif typ == T_AUTHOR:
                handle_author(sock, req, body, key)
            elif typ == T_ACCT:
                handle_acct(sock, req, body, key, acct_log)
            else:
                break
    except Exception as e:
        print(f"Client error: {e}")
    finally:
        sock.close()

def main() -> None:
    parser = argparse.ArgumentParser(description="TACACS+ server")
    parser.add_argument("--host", default="0.0.0.0", help="Listen host")
    parser.add_argument("--port", type=int, default=49, help="Listen port")
    parser.add_argument("--key", default=os.environ.get("TACACS_KEY"), help="TACACS+ shared secret (or TACACS_KEY)")
    parser.add_argument("--acct", default="tac_plus.acct", help="Accounting log file")
    parser.add_argument("--socket-timeout", type=float, default=10.0, help="Client socket timeout in seconds")
    args = parser.parse_args()
    if not args.key:
        parser.error("provide --key or set TACACS_KEY")

    acct_dir = os.path.dirname(args.acct)
    if acct_dir:
        os.makedirs(acct_dir, exist_ok=True)

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((args.host, args.port))
    server.listen(5)

    print(f"TACACS+ lite listening on {args.host}:{args.port}")

    try:
        while True:
            client, addr = server.accept()
            client.settimeout(args.socket_timeout)
            print(f"Connection from {addr}")
            t = threading.Thread(target=handle_client, args=(client, args.key, args.acct), daemon=True)
            t.start()
    except KeyboardInterrupt:
        print("\nShutting down server.")

if __name__ == "__main__":
    main()
