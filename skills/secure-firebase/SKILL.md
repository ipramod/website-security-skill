---
name: secure-firebase
description: Build and test Firebase Security Rules for Cloud Firestore, Realtime Database and Cloud Storage. Use when adding Firebase Auth, client queries, file uploads, custom claims or server functions that use the Admin SDK.
---

# Firebase rules and server access

Start with one screen. An order history page usually makes a list query, a separate read for one order and sometimes a request for a receipt. Write down the path and identity for each. A passing test for one request tells you very little about the others.

Find the rules files named in `firebase.json` and check which database, bucket and emulator the tests use. If the rules are missing, say so. Never infer deployed access from a local file. Use a local demo project and invented records. Do not sign in, deploy rules or contact a live service.

## Match the rules to the data

For a collection where customers may only read their own orders, place a rule like this inside the existing Firestore database match.

```text
match /orders/{orderId} {
  allow get, list: if request.auth != null
                   && resource.data.customerId == request.auth.uid;
}
```

The list query must also constrain `customerId` to the signed-in user. Firestore evaluates what the query could return. It won't fetch every order and filter the results for you. Read any overlapping matches too. A broader allow rule can still grant access.

- For creates, validate required fields, types and ownership using `request.resource.data`. On update, compare the proposed document with `resource.data`. Limit changed fields with `diff().affectedKeys().hasOnly(...)`. Keep payment status, totals and staff notes under server control.
- A permitted Firestore read returns the document. Put private staff data in a separately protected document. Check subcollections and collection group queries on their own.
- In Realtime Database, check parent grants before child rules. Review `.validate` for written data and test deletion explicitly. A validation rule alone cannot prevent a delete.
- For Cloud Storage, check the identity and path on read, list, create, overwrite and delete. Bound upload size and declared type. Verify actual file content in trusted processing before publishing.
- Trace server routes separately. Firestore server libraries bypass Security Rules. Check the route's authentication, permission checks and service account access. App Check alone cannot decide who owns an order.

## Keep the test with the rules

Use the project's existing Emulator Suite with an explicit `demo-` project ID. Confirm every product the test touches is emulated. Load the actual rules in the test setup. If an emulator or rules file is missing, stop and report the gap.

With `@firebase/rules-unit-testing`, seed two customers and an order for each using `withSecurityRulesDisabled` only during setup. Use authenticated and unauthenticated test contexts for requests.

1. Assert that Alice's scoped query succeeds and returns exactly her order. Check her direct read as well.
2. Expect a permission denial for an unrestricted list, a read of Bob's order and a signed-out read. Distinguish a denied request from an unavailable emulator or missing index.
3. If Alice can edit a delivery note, test that edit and a rejected change to the total. Read the stored order again. Only the note should have changed.
4. Clear fixtures and close the test environment even on failure.

For a review, show the smallest rules and query changes for approval. For an implementation, add the tests and run the relevant local suite. List any server routes or products the tests did not cover.

[Firestore queries](https://firebase.google.com/docs/firestore/security/rules-query) · [Rules tests](https://firebase.google.com/docs/rules/unit-tests) · [Cloud Storage](https://firebase.google.com/docs/storage/security)
