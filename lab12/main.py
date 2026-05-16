"""
Auth demo server: Basic Auth + JWT (HS256), implemented with stdlib only.
No external libraries.

Endpoints:
  GET  /public           — anyone
  POST /login            — Basic Auth → returns JWT
  GET  /protected        — requires JWT or Basic Auth (any logged-in user)
  GET  /admin            — requires JWT with role=admin
"""

import base64
import hashlib
import hmac
import json
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

# --- "Database" of users ---
USERS = {
    "alice": {"password": "password123", "role": "user"},
    "admin": {"password": "adminpass",   "role": "admin"},
}

JWT_SECRET = "super-secret-change-me"
JWT_TTL_SECONDS = 60 * 60  # 1 hour


# --- JWT (HS256) implemented from scratch ---
def b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def jwt_encode(payload: dict, secret: str) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    h = b64url_encode(json.dumps(header, separators=(",", ":")).encode())
    p = b64url_encode(json.dumps(payload, separators=(",", ":")).encode())
    signing_input = f"{h}.{p}".encode()
    sig = hmac.new(secret.encode(), signing_input, hashlib.sha256).digest()
    return f"{h}.{p}.{b64url_encode(sig)}"


def jwt_decode(token: str, secret: str) -> dict:
    try:
        h_b64, p_b64, s_b64 = token.split(".")
    except ValueError:
        raise ValueError("Malformed token")
    signing_input = f"{h_b64}.{p_b64}".encode()
    expected = hmac.new(secret.encode(), signing_input, hashlib.sha256).digest()
    if not hmac.compare_digest(expected, b64url_decode(s_b64)):
        raise ValueError("Invalid signature")
    payload = json.loads(b64url_decode(p_b64))
    if "exp" in payload and time.time() > payload["exp"]:
        raise ValueError("Token expired")
    return payload


# --- Basic Auth ---
def parse_basic(header_value: str):
    if not header_value or not header_value.startswith("Basic "):
        return None
    try:
        decoded = base64.b64decode(header_value[6:]).decode()
        username, password = decoded.split(":", 1)
    except Exception:
        return None
    user = USERS.get(username)
    if user and user["password"] == password:
        return {"username": username, "role": user["role"]}
    return None


def parse_bearer(header_value: str):
    if not header_value or not header_value.startswith("Bearer "):
        return None
    try:
        payload = jwt_decode(header_value[7:], JWT_SECRET)
    except ValueError:
        return None
    return {"username": payload.get("sub"), "role": payload.get("role")}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"[{self.address_string()}] {fmt % args}")

    def _send(self, status: int, body: dict, extra_headers=None):
        payload = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        for k, v in (extra_headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(payload)

    def _auth(self):
        auth = self.headers.get("Authorization", "")
        return parse_bearer(auth) or parse_basic(auth)

    def do_GET(self):
        if self.path == "/public":
            return self._send(200, {"message": "Anyone can see this."})

        if self.path == "/protected":
            user = self._auth()
            if not user:
                return self._send(401, {"error": "Authentication required"},
                                  {"WWW-Authenticate": 'Basic realm="api"'})
            return self._send(200, {
                "message": f"Hello {user['username']}, you are authenticated.",
                "role": user["role"],
            })

        if self.path == "/admin":
            user = self._auth()
            if not user:
                return self._send(401, {"error": "Authentication required"})
            if user.get("role") != "admin":
                return self._send(403, {"error": "Admin role required"})
            return self._send(200, {"message": f"Welcome admin {user['username']}."})

        self._send(404, {"error": "Not found"})

    def do_POST(self):
        if self.path == "/login":
            user = parse_basic(self.headers.get("Authorization", ""))
            if not user:
                return self._send(401, {"error": "Invalid credentials"},
                                  {"WWW-Authenticate": 'Basic realm="login"'})
            payload = {
                "sub": user["username"],
                "role": user["role"],
                "iat": int(time.time()),
                "exp": int(time.time()) + JWT_TTL_SECONDS,
            }
            return self._send(200, {
                "token": jwt_encode(payload, JWT_SECRET),
                "expires_in": JWT_TTL_SECONDS,
            })

        self._send(404, {"error": "Not found"})


def main():
    host, port = "0.0.0.0", 8000
    print(f"Auth demo listening on http://{host}:{port}")
    print("Users:")
    for name, info in USERS.items():
        print(f"  {name} / {info['password']}  (role={info['role']})")
    HTTPServer((host, port), Handler).serve_forever()


if __name__ == "__main__":
    main()
