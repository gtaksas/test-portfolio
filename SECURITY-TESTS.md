# API Input Validation — Security Test Report

## Overview

This report documents a set of negative tests performed against a locally running API checkout endpoint.

**Test category:** API input validation 
**Environment:** Local development environment 
**Test data:** Synthetic data 
**Endpoint:** `POST /api/checkout`

## Test cases and results

| Test case | Expected result | Actual result |
|---|---:|---:|
| JSON `null` body | HTTP 400 | HTTP 400 — PASS |
| JSON array body | HTTP 400 | HTTP 400 — PASS |
| SQL-like string supplied as quantity | HTTP 400 | HTTP 400 — PASS |
| SQL-like string supplied as shipping method | HTTP 400 | HTTP 400 — PASS |
| Array supplied as shipping method | HTTP 400 | HTTP 400 — PASS |

**Result: 5/5 tests passed.**

## Observations

- Non-object JSON request bodies were rejected.
- Invalid quantity values were rejected.
- Invalid shipping method values and data types were rejected.
- The endpoint returned HTTP 400 for all tested invalid requests.
- The local Worker logs confirmed the five rejected requests.

## Scope and limitations

These tests verify specific request-validation behavior. They do not establish that the entire application is secure.

The following areas require separate testing:

- SQL injection resistance in persisted text fields.
- Authentication and authorization, where applicable.
- Payment webhook signature verification and replay handling.
- Database integrity under unexpected input.
- Rate limiting and request-size limits.
- Shipping-provider integration.

## Responsible testing

All tests were performed against a local development instance using synthetic data. No production customer information or live payment credentials were used in the test requests.

