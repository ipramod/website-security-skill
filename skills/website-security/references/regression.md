# Leave a test behind

When a developer asks for a fix, write the smallest test that would catch the same mistake next month. Start with the test framework and fixtures they already use. For a review, show the proposed test with the patch and wait for approval before changing files.

Run the focused test against the original local behavior when possible. A failing assertion about the wrong customer is useful. A missing database or a broken import is a setup problem. Fix the setup or record the gap. Never revert someone's work just to produce a failure.

After the change, rerun that same test and the surrounding suite. Record the command, expected result and actual result. Say what you could not exercise. Keep real emails, external accounts and live payment providers out of the fixtures.

## Two tests you can reuse

The general skill includes [regression.js](../scripts/regression.js). Copy it into the project's test helpers as `regression.cjs` for Node, including projects that use ES modules. It uses no packages. The browser demo calls the same functions.

### Private order history

Seed two test customers with one order each. Have the local test client authenticate separately for each session. This example assumes that the endpoint promises a list of objects containing only `id`. Change the expected fields in the helper to match the endpoint's contract. Keep the raw response rows intact in the adapter so that an unexpected field fails the test.

```js
const checks = require("./regression.cjs");

async function checkOrderHistory(client, alice, bob) {
  const results = await checks.orders(async session => {
    const response = await client.as(session).get("/orders");
    if (response.status !== 200) throw new Error("Order history request failed");
    return response.body;
  }, alice, bob);
  checks.assertPassed(results);
}
```

Pass customers shaped like `{ session: aliceSession, id: "A1" }`, where `id` is the order ID. The helper reads as Alice, then Bob, then Alice again. Keep the cache warm between requests. Add separate tests for logout, page two, exports and a revoked membership if those paths exist.

### One enquiry, one notification

Start with an empty disposable store and replace the mail queue with a fake. Use the real local form handler. Check the response in the adapter so that a server error cannot masquerade as successful deduplication.

```js
async function checkBookingForm(submitLocally, store, fakeQueue) {
  const results = await checks.enquiries(submitLocally, async () => ({
    saved: await store.countBookings(),
    queued: fakeQueue.messages.length,
  }));
  checks.assertPassed(results);
}
```

`submitLocally` receives `{ requestId, email }`. Supply the other required fields, preserve the ID and throw if the submission fails. The first two requests share the same ID. The third is a separate booking from the same email address. The test catches a retry that queues work twice and a deduplication rule that silently drops the next booking.

These adapters illustrate the interface. Replace their method names with the project's own helpers. The checks cover sequential requests. Test concurrent delivery and a mail worker losing its acknowledgement separately.

## For any other stack

Use the same arrangement in the native runner. In Django, for example, sign in with the test client, request the page twice with different users and assert the complete list of IDs after each call. In Laravel, make both requests with `actingAs` and assert the JSON fields and database state. Keep at least one permitted action in each test group so a change that denies every request cannot pass.
