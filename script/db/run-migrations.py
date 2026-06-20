import base64
import hashlib
import hmac
import os
import socket
import struct
from pathlib import Path


HOST = os.getenv("PGHOST", "localhost")
PORT = int(os.getenv("PGPORT", "5432"))
USER = os.getenv("PGUSER", "smart")
PASSWORD = os.getenv("PGPASSWORD", "smartpass")
DATABASE = os.getenv("PGDATABASE", "smartlearn")
MIGRATION_DIR = Path(os.getenv("MIGRATION_DIR", "db/migration"))


def recvall(sock, size):
    data = b""
    while len(data) < size:
        chunk = sock.recv(size - len(data))
        if not chunk:
            raise RuntimeError("connection closed")
        data += chunk
    return data


def read_msg(sock):
    msg_type = recvall(sock, 1)
    length = struct.unpack("!I", recvall(sock, 4))[0]
    return msg_type, recvall(sock, length - 4)


def send_msg(sock, msg_type, payload=b""):
    sock.sendall(msg_type + struct.pack("!I", len(payload) + 4) + payload)


def parse_error(payload):
    fields = {}
    for part in payload.split(b"\x00"):
        if part:
            fields[part[:1].decode(errors="ignore")] = part[1:].decode(errors="replace")
    return fields


def hmac_sha(key, message):
    return hmac.new(key, message, hashlib.sha256).digest()


def connect():
    sock = socket.create_connection((HOST, PORT), timeout=10)
    params = (
        b"user\x00" + USER.encode() +
        b"\x00database\x00" + DATABASE.encode() +
        b"\x00client_encoding\x00UTF8\x00\x00"
    )
    startup = struct.pack("!I", 196608) + params
    sock.sendall(struct.pack("!I", len(startup) + 4) + startup)

    nonce = base64.b64encode(os.urandom(18)).decode().rstrip("=")
    client_first_bare = f"n={USER},r={nonce}"

    while True:
        msg_type, payload = read_msg(sock)
        if msg_type == b"R":
            auth_code = struct.unpack("!I", payload[:4])[0]
            if auth_code == 0:
                continue
            if auth_code == 3:
                send_msg(sock, b"p", PASSWORD.encode() + b"\x00")
            elif auth_code == 5:
                salt = payload[4:8]
                inner = hashlib.md5((PASSWORD + USER).encode()).hexdigest().encode()
                password = "md5" + hashlib.md5(inner + salt).hexdigest()
                send_msg(sock, b"p", password.encode() + b"\x00")
            elif auth_code == 10:
                mechanisms = payload[4:].split(b"\x00")
                if b"SCRAM-SHA-256" not in mechanisms:
                    raise RuntimeError(f"unsupported SASL mechanisms: {mechanisms}")
                first = ("n,," + client_first_bare).encode()
                body = b"SCRAM-SHA-256\x00" + struct.pack("!I", len(first)) + first
                send_msg(sock, b"p", body)
            elif auth_code == 11:
                server_first = payload[4:].decode()
                attrs = dict(item.split("=", 1) for item in server_first.split(","))
                combined_nonce = attrs["r"]
                salt = base64.b64decode(attrs["s"])
                iterations = int(attrs["i"])
                client_final_without_proof = f"c=biws,r={combined_nonce}"
                auth_message = f"{client_first_bare},{server_first},{client_final_without_proof}"
                salted_password = hashlib.pbkdf2_hmac("sha256", PASSWORD.encode(), salt, iterations)
                client_key = hmac_sha(salted_password, b"Client Key")
                stored_key = hashlib.sha256(client_key).digest()
                signature = hmac_sha(stored_key, auth_message.encode())
                proof = bytes(a ^ b for a, b in zip(client_key, signature))
                final = f"{client_final_without_proof},p={base64.b64encode(proof).decode()}"
                send_msg(sock, b"p", final.encode())
            elif auth_code == 12:
                continue
            else:
                raise RuntimeError(f"unsupported authentication code: {auth_code}")
        elif msg_type in (b"S", b"K"):
            continue
        elif msg_type == b"Z":
            return sock
        elif msg_type == b"E":
            raise RuntimeError(parse_error(payload))


def split_sql(sql):
    statements = []
    current = []
    in_single = False
    dollar_tag = None
    index = 0

    while index < len(sql):
        char = sql[index]
        pair = sql[index:index + 2]

        if dollar_tag:
            if sql.startswith(dollar_tag, index):
                current.append(dollar_tag)
                index += len(dollar_tag)
                dollar_tag = None
                continue
            current.append(char)
            index += 1
            continue

        if in_single:
            current.append(char)
            if char == "'":
                if index + 1 < len(sql) and sql[index + 1] == "'":
                    current.append(sql[index + 1])
                    index += 2
                    continue
                in_single = False
            index += 1
            continue

        if pair == "--":
            end = sql.find("\n", index)
            if end == -1:
                break
            current.append(sql[index:end + 1])
            index = end + 1
            continue

        if pair == "/*":
            end = sql.find("*/", index + 2)
            if end == -1:
                break
            current.append(sql[index:end + 2])
            index = end + 2
            continue

        if char == "'":
            in_single = True
            current.append(char)
            index += 1
            continue

        if char == "$":
            end = sql.find("$", index + 1)
            if end != -1:
                tag = sql[index:end + 1]
                if all(c.isalnum() or c in "_$" for c in tag):
                    dollar_tag = tag
                    current.append(tag)
                    index = end + 1
                    continue

        if char == ";":
            statement = "".join(current).strip()
            if statement:
                statements.append(statement)
            current = []
        else:
            current.append(char)
        index += 1

    statement = "".join(current).strip()
    if statement:
        statements.append(statement)
    return statements


def execute(sock, statement):
    send_msg(sock, b"Q", statement.encode("utf-8") + b"\x00")
    while True:
        msg_type, payload = read_msg(sock)
        if msg_type == b"E":
            raise RuntimeError(parse_error(payload))
        if msg_type == b"Z":
            return


def main():
    sock = connect()
    try:
        total = 0
        for path in sorted(MIGRATION_DIR.glob("V*.sql")):
            print(f"Applying {path}...")
            for statement in split_sql(path.read_text(encoding="utf-8")):
                execute(sock, statement)
                total += 1
        print(f"Applied {total} SQL statements.")
    finally:
        send_msg(sock, b"X")
        sock.close()


if __name__ == "__main__":
    main()
