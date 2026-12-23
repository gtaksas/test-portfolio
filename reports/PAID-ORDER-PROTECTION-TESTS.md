# Paid-Order Protection — Webhook Security Test Report

## 1. Objective

Verify that an expiration webhook cannot change an order that has already been paid.

This protects order integrity when payment and expiration notifications arrive in an unexpected order.

## 2. Test Environment

- Payment provider: Stripe
- Environment: Stripe test mode
- Application: Local development server
- Database: Local development database
- Webhook signature: Valid HMAC signature using the local webhook signing secret

## 3. Preconditions

- A paid test order exists in the database.
- The order has an associated Stripe Checkout Session ID.
- The local webhook endpoint is running.
- The local webhook signing secret is configured.

## 4. Reproduction Steps

1. Complete a test checkout and confirm that the associated order has status `paid`.
2. Construct a synthetic `checkout.session.expired` event referencing the existing paid order and its Checkout Session ID.
3. Sign the event using the local webhook signing secret and the expected Stripe signature format.
4. Send the event directly to the local webhook endpoint.
5. Inspect the HTTP response.
6. Query the order table and verify that the order remains paid.
7. Query the `stripe_events` table and verify that the synthetic expiration event was not recorded.

### 4.2 Automated Reproduction

```python
python3 scripts/test_paid_order_protection.py \
  --order-id "YOUR_PAID_ORDER_ID" \
  --session-id "YOUR_PAID_SESSION_ID"
```
  
Run from the repository root against a local development server. Replace the placeholders with identifiers from your own test database. Never use production endpoints or production customer data.

## 5. Expected Results

- The webhook accepts the valid signature.
- The endpoint returns HTTP 200.
- The existing order remains `paid`.
- The expiration event is not recorded as processed.
- The original successful payment event remains recorded.

## 6. Observed Results

| Check | Result |
|---|---|
| Synthetic event signature accepted | Passed |
| Webhook response | HTTP 200 |
| Paid order downgraded | No |
| Order remains paid | Passed |
| Expiration event recorded | No |
| Original payment event preserved | Passed |

## 7. Conclusion

**Test result: PASSED**

The tested implementation prevented a late expiration notification from downgrading an already-paid order.

The order remained in the paid state, and the synthetic expiration event was not recorded.

## 8. Scope and Limitations

This test used a synthetic event with a valid local webhook signature. It verified the application's state-transition protection but did not simulate an actual Stripe-generated expiration event for a completed payment.

Concurrent webhook delivery and downstream fulfilment protection require separate tests.
