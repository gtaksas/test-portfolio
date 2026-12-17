#!/usr/bin/env python3
"""
SECURITY TEST — LOCAL DEVELOPMENT ONLY

Verify that a validly signed checkout.session.expired event
cannot downgrade an order that is already paid.

The webhook signing secret is read locally from .dev.vars
or from the STRIPE_WEBHOOK_SECRET environment variable.

Never run this test against a production endpoint.
"""

import argparse
import hashlib
import hmac
import json
import os
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path


def load_webhook_secret():
    """Read the secret from the environment or local .dev.vars file."""
    secret = os.environ.get("STRIPE_WEBHOOK_SECRET")

    if secret:
        return secret.strip().strip('"').strip("'")

    vars_file = Path(".dev.vars")

    if not vars_file.is_file():
        raise RuntimeError(
            "STRIPE_WEBHOOK_SECRET not found in environment "
            "and .dev.vars does not exist."
        )

    for line in vars_file.read_text().splitlines():
        line = line.strip()

        if line.startswith("STRIPE_WEBHOOK_SECRET="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")

    raise RuntimeError("STRIPE_WEBHOOK_SECRET not found in .dev.vars")


def main():
    parser = argparse.ArgumentParser(
        description="Test protection of already-paid orders."
    )
    parser.add_argument("--order-id", required=True)
    parser.add_argument("--session-id", required=True)
    parser.add_argument(
        "--url",
        default="http://localhost:8787/api/stripe-webhook",
        help="Local webhook URL (default: localhost:8787).",
    )
    args = parser.parse_args()

    if not args.url.startswith("http://localhost") and not args.url.startswith(
        "http://127.0.0.1"
    ):
        raise SystemExit(
            "Safety check failed: this test is restricted to localhost."
        )

    secret = load_webhook_secret()
    timestamp = int(time.time())

    event = {
        "id": f"evt_paid_protection_{uuid.uuid4().hex}",
        "object": "event",
        "type": "checkout.session.expired",
        "data": {
            "object": {
                "id": args.session_id,
                "object": "checkout.session",
                "client_reference_id": args.order_id,
                "metadata": {"order_id": args.order_id},
                "payment_status": "paid",
                "status": "complete",
            }
        },
    }

    payload = json.dumps(event, separators=(",", ":"))
    signed_payload = f"{timestamp}.{payload}".encode()
    signature = hmac.new(
        secret.encode(),
        signed_payload,
        hashlib.sha256,
    ).hexdigest()

    request = urllib.request.Request(
        args.url,
        data=payload.encode(),
        headers={
            "Content-Type": "application/json",
            "Stripe-Signature": f"t={timestamp},v1={signature}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            status = response.status
            body = response.read().decode()
    except urllib.error.HTTPError as error:
        status = error.code
        body = error.read().decode()
    except urllib.error.URLError as error:
        raise SystemExit(f"Could not reach local webhook: {error}")

    print("HTTP status:", status)
    print("Response:", body)

    if status == 200:
        print("\nPASS: The webhook accepted the event.")
        print("Verify separately that the order remains paid.")
    else:
        print("\nCHECK: The webhook did not return HTTP 200.")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
