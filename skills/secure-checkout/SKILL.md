---
name: secure-checkout
description: Build or review checkout, payment callbacks, subscriptions, webhook handlers, order fulfillment, refunds, credits and duplicate event handling. Use when integrating a payment provider or making order processing safe to retry.
---

# Checkout and webhook delivery

A payment provider may send the same notification twice. Decide which action must happen only once, such as extending a subscription, issuing a receipt or restoring stock.

## Confirm the order and payment

- Use the provider's supported checkout or tokenized payment flow. Keep private API credentials on the server. Do not handle card data in application logs, tests or fixtures.
- Derive price, currency, account, discount eligibility and stock from trusted records. Bind the provider transaction to the local order. Check that the buyer can access that order. A success redirect is a display event. Fulfillment requires trusted payment confirmation.
- For hosted shops, work through the provider's supported settings and extension points. If the user controls only the theme, identify the required webhook or integration work separately.

## Make retries safe

1. Create a durable local order before submitting a charge request. Use the provider's idempotency mechanism for retries of the same intent. Keep changed amounts or items separate.
2. At the callback boundary, validate the event using the maintained provider SDK and its required request representation. Apply freshness, merchant, environment and event-type checks. Confirm amount, currency and order identity before fulfillment.
3. Store each event ID once per provider account. Also check whether the order has already been fulfilled. Different event IDs can describe the same payment.
4. Save the order change and its queued job in one transaction, or use the project's equivalent reliable queue pattern. Acknowledge the event only when the work is safely stored. Give the worker its own deduplication key so retries can finish interrupted jobs.
5. Define how delayed, refunded, disputed or out-of-order events affect the order. Keep pending orders recoverable. Never silently grant access on a timeout.

## Verify using fake provider events

| Scenario | Expected result |
|---|---|
| Redirect arrives before confirmation | Order stays pending and no entitlement is granted |
| One valid payment arrives twice | One paid transition and one fulfillment record |
| Two events refer to the same business effect | A second event ID cannot create a second grant |
| Wrong amount or an unverified event | No paid transition. A redacted diagnostic is available. |
| Worker stops after a durable write | Retry completes outstanding work without another charge |
| Partial refund followed by an older success | State follows the refund policy and reconciles to the ledger |

Implement the requested local feature or show a proposed review fix for approval. Use synthetic records, stubbed callbacks and no real charges, messages, keys or external service calls. Report provider-specific assumptions and untested behavior.

See the [Stripe webhook guide](https://docs.stripe.com/webhooks) for a concrete provider example. Follow the actual provider's event and retry contract.
