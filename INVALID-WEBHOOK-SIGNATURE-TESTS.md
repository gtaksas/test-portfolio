# Invalid Webhook Signature — Security Test Report

## 1. Objective

Verify that the webhook endpoint rejects fabricated payment events that do not have a valid Stripe signature.

An attacker must not be able to mark an order as paid by submitting a forged webhook payload.

## 2. Test Environment

- Payment provider: Stripe
- Environment: Stripe test mode
- Application: Local development server
- Database: Local development database
- Request: Synthetic `checkout.session.completed` event
- Signature: Intentionally invalid

## 3. Preconditions

- A pending test order exists in the database.
- The order has an associated Checkout Session ID.
- The local webhook endpoint is running.
- The webhook signing secret is configured.

## 4. Reproduction Steps

1. Create a new unpaid test checkout.
2. Confirm that its order has status `pending`.
3. Construct a synthetic `checkout.session.completed` event containing:
   - The pending order ID.
   - Its associated Checkout Session ID.
   - A claimed payment status of `paid`.
   - The expected order amount and currency.
4. Send the event to the local webhook endpoint with an intentionally invalid signature.
5. Inspect the HTTP response.
6. Query the order table to verify that its status remains `pending`.
7. Query the `stripe_events` table to verify that the fabricated event ID was not recorded.

### 4.2 Automated Reproduction

```python
python3 scripts/test_invalid_webhook_signature.py \
  --order-id "YOUR_PENDING_ORDER_ID" \
  --session-id "YOUR_PENDING_SESSION_ID" \
  --amount-huf YOUR_AMOUNT_HUF
```
  
Run from the repository root against a local development server. Replace the placeholders with identifiers from your own test database. Never use production endpoints or production customer data.


## 5. Expected Results

- The webhook rejects the invalid signature.
- The endpoint returns HTTP 400 or another appropriate client error.
- The order remains `pending`.
- No fabricated event is recorded.
- No payment status transition occurs.

## 6. Observed Results

| Check | Result |
|---|---|
| Forged payment event submitted | Passed |
| Invalid signature rejected | Passed |
| Webhook response | HTTP 400 |
| Error response | `Invalid signature` |
| Order remains pending | Passed |
| Fabricated event recorded | No |

## 7. Conclusion

**Test result: PASSED**

The webhook rejected the fabricated payment event because its signature was invalid.

Despite the payload claiming that payment had succeeded and containing the expected order details, the application did not change the order status or record the event.

## 8. Scope and Limitations

This test verifies rejection of an event with an invalid signature.

It does not independently verify every possible malformed signature, timestamp-tolerance failure, replay scenario, or a validly signed event with incorrect payment details. Those require separate tests.
