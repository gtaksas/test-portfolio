#!/usr/bin/env python3
"""
SECURITY TEST — LOCAL DEVELOPMENT ONLY

Submit a fabricated checkout.session.completed event with
an intentionally invalid Stripe signature.

The expected result is HTTP 400 and no order state change.

Never run this test against a production endpoint.
"""

import argparse
import json
import time
import urllib.error
import urllib.request
import uuid


def main():
    parser = argparse.ArgumentParser(
        description="Test rejection of forged payment webhooks."
    )
    parser.add_argument("--order-id", required=True)
    parser.add_argument("--session-id", required=True)
    parser.add_argument(
        "--amount-huf",
        type=int,
        required=True,
        help="Expected order total in whole HUF, not minor units.",
    )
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

    if args.amount_huf <= 0:
        raise SystemExit("--amount-huf must be greater than zero.")

    event = {
        "id": f"evt_forged_payment_{uuid.uuid4().hex}",
        "object": "event",
        "type": "checkout.session.completed",
        "data": {
            "object": {
                "id": args.session_id,
                "object": "checkout.session",
                "client_reference_id": args.order_id,
                "metadata": {"order_id": args.order_id},
                "payment_status": "paid",
                "status": "complete",
                "amount_total": args.amount_huf * 100,
                "currency": "huf",
            }
        },
    }

    payload = json.dumps(event).encode()

    # Deliberately invalid 64-character hexadecimal signature.
    invalid_signature = "0" * 64

    request = urllib.request.Request(
        args.url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Stripe-Signature": (
                f"t={int(time.time())},v1={invalid_signature}"
            ),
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

    if status == 400 and "Invalid signature" in body:
        print("\nPASS: The forged payment event was rejected.")
    else:
        print("\nFAIL: The expected invalid-signature rejection was not received.")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
