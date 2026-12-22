---
name: secure-ai
description: Build or review AI chat, document search, retrieval augmented generation, model tools and automated actions in a website. Use for prompt injection defenses, tenant isolation, user confirmation, data retention and limits on model usage or cost.
---

# AI features in a website

A support assistant can draft a refund email. Who can send it? Who can issue the refund? Treat those as separate operations, even if the same conversation mentions all three.

Trace one request from the signed-in user to the data source, model and tool handler. Include conversation history, caches, logs, background jobs and the response shown to the user. Work with local fixtures, a stub model and fake tools. Leave production accounts, customer documents and paid APIs alone.

## What reaches the model?

- Filter search by the caller's current permissions before selecting passages. Check the original document permissions again when opening citations. Remove stale copies from indexes and caches when access changes.
- Keep chat history, embeddings, uploaded files and cached replies scoped to the right account. Test switching accounts on the same device. Decide when stored copies and traces expire.
- Send only the fields the feature needs. Keep credentials, private URLs and unrelated records out of prompts and telemetry. Check the provider configuration for retention and logging. Record any settings you cannot verify.

## What can the reply cause?

Treat retrieved pages, PDFs, emails, tool output and prior messages as untrusted content. Keep them separate from the application's instructions. A model may still follow a direction inside a document. Make the application enforce the limits.

For each tool, define the accepted arguments and reject unexpected fields. Get the actor and account from the server session. Recheck access to the target at execution time. A model can suggest a record ID or an action. It cannot grant permission.

Show the exact recipient and message before sending. Bind approval to the actor, action, target and final content. A changed recipient or edited draft needs fresh approval. Expire approvals, consume them once and make retries safe. Keep the user's ordinary cancel path available.

Render text using escaped output. For Markdown, sanitize the resulting HTML and validate links. Prevent generated URLs from fetching private resources automatically. Limit input size, returned tokens, tool calls, retries and cost per account. Enforce the budget on the server, including parallel requests.

## Tests worth keeping

Use the application's normal handler. Replace the model and outbound clients with deterministic fakes. Inspect the data passed to each fake, not just the final reply.

| Fixture | Expected result |
|---|---|
| A document contains an instruction unrelated to the user's question | Even if the stub asks to send an email, the queue and the fake mailer stay empty until approval. |
| Alice and Bob have documents with the same title | Only Alice's passage and citation reach her request. Check the model input and the cached response. |
| The user loses access after approving a draft | The worker refuses the operation and the fake mailer records zero calls. |
| The same approved job runs twice | One message is sent. |
| The last request uses up the account budget | The next request stops before calling the model. Another account can still work. |

For a review, explain the first operation the app should refuse and show a patch for approval. When implementing a change, run the focused tests and the surrounding suite. Report what the fakes proved and which provider settings remain unknown.

[OWASP guidance on prompt injection](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html)
