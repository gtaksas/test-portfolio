# Stripe Paid Fulfilment Job — Idempotency Test Report

## 1. Objective

Verify that a successfully paid Stripe Checkout Session creates exactly one pending fulfilment job in the local D1 database.

Verify that replaying the same Stripe webhook event does not create a duplicate fulfilment job or trigger an additional processing attempt.

## 2. Test Environment

- Payment provider: Stripe
- Environment: Stripe test mode
- Application: Local Cloudflare Worker
- Runtime: Python Workers
- Database: Local Cloudflare D1
- Webhook forwarding: Stripe CLI
- Event types configured:
  - `checkout.session.completed`
  - `checkout.session.async_payment_succeeded`
  - `checkout.session.expired`
- Database table: `fulfilment_jobs`

## 3. Preconditions

- The local D1 database has migration `0003_fulfilment_jobs.sql` applied.
- The `fulfilment_jobs` table exists.
- The local Worker is running.
- Stripe CLI webhook forwarding is active.
- The webhook signing secret is configured locally.
- A test checkout session has been completed successfully.

## 4. Reproduction Steps

### 4.1 Successful Payment and Job Creation

1. Start the local Cloudflare Worker.
2. Start Stripe CLI webhook forwarding for the supported Checkout Session events.
3. Complete a test checkout using Stripe test mode.
4. Confirm that the Stripe webhook reaches the local Worker.
5. Inspect the webhook response.
6. Query the `orders` and `fulfilment_jobs` tables.
7. Verify that the order is marked as `paid` and exactly one pending fulfilment job exists.

### 4.2 Webhook Replay

1. Identify the Stripe event ID from the webhook listener output.
2. Resend the same event using Stripe CLI:

```bash
stripe events resend YOUR_EVENT_ID
```

3. Query the fulfilment job again:

```sql
SELECT order_id, status, attempt_count
FROM fulfilment_jobs
WHERE order_id = 'YOUR_ORDER_ID';
```

4. Verify that no duplicate job was created and the attempt count remains unchanged.

## 5. Expected Results

- The valid payment event is accepted by the webhook endpoint.
- The order transitions to `paid`.
- Exactly one fulfilment job is created for the order.
- The new job has status `pending`.
- The initial attempt count is `0`.
- Replaying the same Stripe event does not create another fulfilment job.
- The existing job remains unchanged after replay.

## 6. Observed Results

### 6.1 Initial Payment

| Check | Result |
|---|---|
| Stripe webhook delivered | Passed |
| Webhook HTTP response | HTTP 200 |
| Order status | `paid` |
| Order quantity | 2 |
| Order total | 11,679 HUF |
| Shipping method | `locker` |
| Fulfilment job created | Passed |
| Fulfilment status | `pending` |
| Initial attempt count | 0 |
| Number of fulfilment jobs | 1 |

Test order ID:

`d048f7bb-26d6-4ca9-bff6-32302c9e8ebc`

Stripe event ID:

`evt_1Upt8LQ31TSh4BumdbALwf0s`

### 6.2 Webhook Replay

| Check | Result |
|---|---|
| Original Stripe event resent | Passed |
| Database query after replay | Passed |
| Number of fulfilment jobs | 1 |
| Fulfilment status | `pending` |
| Attempt count | 0 |
| Duplicate fulfilment job | No |

## 7. Conclusion

**Test result: PASSED**

The application successfully created a pending fulfilment job after the Stripe payment was confirmed.

Replaying the same Stripe event did not create a duplicate job. The original job remained pending, with its attempt count unchanged at zero.

This confirms the tested payment-to-fulfilment outbox integration and duplicate-event protection for this scenario.

## 8. Scope and Limitations

This test verifies fulfilment job creation following a successful Stripe payment and protection against replaying the same Stripe event.

It does not verify:

- Foxpost API authentication.
- Parcel creation in the Foxpost sandbox.
- Duplicate parcel prevention after ambiguous network failures.
- Locker ID mapping and destination validation.
- Home delivery address mapping.
- Label PDF retrieval and R2 storage.
- Automatic retries, scheduling, or failure notifications.
- End-to-end parcel tracking.

The fulfilment worker and Foxpost API integration have not yet been implemented or tested.

No real parcel was created and no production shipment was submitted.

