
import json
import urllib.request
import urllib.error
from urllib.parse import urlparse

URL = "http://localhost:8787/api/checkout"

parsed = urlparse(URL)
if parsed.hostname not in ("localhost", "127.0.0.1", "::1"):
    raise ValueError("Tests are restricted to localhost.")

base = {
    "quantity": 1,
    "shipping_method": "locker",
    "pickup_point": {
        "place_id": "hu350",
        "operator_id": "foxpost",
        "name": "Test point",
        "address": "Test address",
        "city": "Budapest",
        "zip": "1000",
    },
}

tests = [
    ("JSON null", None),
    ("JSON array", []),
    ("SQL-like quantity", {**base, "quantity": "1 OR 1=1"}),
    ("SQL-like shipping method", {
        **base,
        "shipping_method": "' OR 1=1 --",
    }),
    ("Array shipping method", {
        **base,
        "shipping_method": [],
    }),
]

for name, payload in tests:
    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(request) as response:
            status = response.status
            body = response.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        status = error.code
        body = error.read().decode("utf-8")

    result = "PASS" if status == 400 else "CHECK"
    print(f"[{result}] {name}: HTTP {status}")
    if result == "CHECK":
        print(f"       Response: {body[:300]}")
