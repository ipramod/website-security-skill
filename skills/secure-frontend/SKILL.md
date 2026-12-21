---
name: secure-frontend
description: Build or review safe rendering for HTML, CMS pages, JavaScript components, Markdown, rich text, embeds and previews. Use for XSS prevention, client-side secrets, safe links, content policies, frontend caching and privacy when displaying dynamic website content.
---

# Public output and private data

Start with what each audience should see. Check the initial HTML, serialized application state, public build files, browser storage and cached pages. A hidden field may still be in the response.

## Match each type of content to a test

| Content | Implementation | Local check |
|---|---|---|
| Ordinary text | Use an escaped template binding or DOM `textContent`. Preserve legitimate punctuation and Unicode. | A title such as `R&D <draft>` appears literally without creating a new element. |
| Rich text or Markdown | Allow required formatting through a maintained sanitizer after conversion to HTML. Use the same policy in editor previews and saved content. | Required headings and paragraphs survive. Disallowed attributes are absent. |
| Links or redirects | Parse with the platform URL API. Allow only required schemes and destinations, and provide a safe fallback. | Approved internal links and intentional external links work. Invalid input does not navigate. |
| Third-party widgets | Restrict providers, frames and permissions to the feature. Verify message origin, sender and schema. Send only the necessary data. | An approved fixture updates the widget. An unrecognized message leaves application state unchanged. |
| Personalized pages | Keep private content out of public generation and shared caches. Invalidate client state after logout or account changes. | Two synthetic accounts sharing a test cache see their own data only. |

## Check the page and the build output

- For plain HTML and browser scripts, create DOM elements and assign text directly. For frameworks, use default escaped interpolation. Review intentional HTML rendering separately.
- In a CMS, use the platform's escaping function for the output location. Separate who can author content from which markup the renderer accepts. Test editor, preview and published views.
- For SSR, hydration and static export, select the fields for the public response explicitly. Keep privileged configuration in a server-only integration. Check the final public bundle with a unique dummy marker without printing its contents.
- For analytics, avoid private values in URLs, event labels and replay recordings. Preserve the user's consent choices. Test that sensitive fields remain excluded even on validation errors.
- Coordinate browser policy with the actual host. If changing CSP, inventory required resources and check compatibility before enforcement. Include navigation, sign-in, payments, lazy-loaded modules and error states.

Use a trusted local preview with test data. Check the page with a keyboard, trigger a validation error and inspect what reaches the mock service. If you can't run a browser, add component or template tests and state which browser checks remain.

Implement requested changes locally. For a review, show a minimal proposed patch for approval. Treat content as data, avoid live accounts and never copy private data into output.

See [OWASP guidance on safe rendering](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html).
