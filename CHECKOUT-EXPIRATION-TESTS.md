# Checkout Session Expiration — Test Report

## 1. Objective

Verify that an expired Stripe Checkout Session correctly updates its associated order and records the corresponding webhook event.

The application must handle expiration without incorrectly changing an order that has already been paid.

## 2. Test Environment

- Payment provider: Stripe
- Environment: Stripe test mode
- Webhook delivery: Stripe CLI forwarding
- Application: Local development server
- Database: Local development database

## 3. Preconditions

- The application is running locally.
- The Stripe CLI webhook listener is active.
- The webhook signing secret is configured in the local development environment.
- Database migrations have been applied.
- A new unpaid Checkout Session has been created.

## 4. Reproduction Steps

1. Open the application's checkout page.
2. Select a product and shipping method.
3. Proceed to Stripe Checkout.
4. Do not complete the payment.
5. Retrieve the pending order and its Stripe Checkout Session ID from the local database.
6. Explicitly expire the open session using the Stripe CLI:

   ```bash
   stripe post /v1/checkout/sessions/<session_id>/expire
   ```

7. Observe the incoming webhook in the Stripe CLI listener.
8. Inspect the associated order in the database.
9. Inspect the `stripe_events` table for the corresponding event.

## 5. Expected Results

- Stripe emits a `checkout.session.expired` event.
- The webhook endpoint responds with HTTP 200.
- The matching order changes from `pending` to `expired`.
- The expiration event is recorded in the database.
- The event is associated with the correct order.
- No payment is recorded for the expired checkout.

## 6. Observed Results

| Check | Result |
|---|---|
| Checkout Session created | Passed |
| Session explicitly expired | Passed |
| `checkout.session.expired` event received | Passed |
| Webhook response | HTTP 200 |
| Order status changed to `expired` | Passed |
| Event recorded in database | Passed |
| Event linked to correct order | Passed |

The database showed the expected `expired` order status and one corresponding `checkout.session.expired` event.

## 7. Conclusion

**Test result: PASSED**

The tested implementation correctly handled an expired Stripe Checkout Session. The webhook was successfully delivered, the matching order was marked as expired, and the event was recorded against the correct order.

## 8. Scope and Limitations

This test verifies the normal expiration flow for an unpaid Checkout Session.

It does not independently verify:

- An expiration event arriving after an order has already been paid.
- Concurrent paid and expired webhook deliveries.
- Duplicate expiration event delivery.
- Production webhook behaviour.

These scenarios require separate tests before production deployment.
