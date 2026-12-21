---
name: secure-uploads
description: Implement or review uploads, avatars, form attachments, document previews, private downloads, object storage and signed file links. Use for file validation, storage permissions, upload quotas, cleanup and download access in any web stack.
---

# File uploads and private downloads

First decide who may create, view, replace and delete a file. A public avatar and a private invoice need different delivery rules. Preserve the site's existing storage provider.

## Where does the file go?

- **Application receives bytes** — Align request limits at the proxy, framework and storage layer. Budget the complete request, including multipart overhead. Stop oversized requests early.
- **Browser uploads directly** — Issue a short-lived grant for one authorized destination and operation. Assign the key on the server. Keep the object private until trusted processing confirms the stored object and its expected version. A browser's completion message alone cannot approve it.
- **Managed CMS or media provider** — Verify the configured role, media visibility, size and transformation settings. Record settings that only the provider can confirm. Never promise a private document is protected by an unlisted URL alone.

## Store and serve the file

1. Generate an opaque storage identifier. Keep a sanitized display name separately. Restrict formats to what the product needs and verify content with a maintained parser. Bound dimensions, decoding work and expanded size as applicable.
2. Store the initial object outside the executable web root in a private pending state. Restrict processor permissions. If the product requires scanning or transformation, keep the file unavailable until it succeeds. Publish only the approved version or derivative.
3. Authorize every download against the current user and record. Stream the response or issue a short-lived link with limited scope. For immediate revocation, choose a checked delivery path that can enforce it. Set the appropriate content type, download disposition, nosniff and cache policy.
4. On replacement, retain the last approved version until the new one succeeds. On rejection, cancellation or expiration, clean up pending objects and metadata. Apply retention to previews, thumbnails and cached copies too.

## Test failed uploads and replacements

Use small test files and mock storage. Upload and retrieve a valid file. Try a file whose contents don't match its declared type, then simulate a processing error and a cancellation. Check which files remain, whether any download link was issued and whether the last approved version is still available. Verify that another account cannot retrieve a private file. For public images, check that only the intended version is public.

Build the requested change using existing project libraries. For review, show the proposed edit and wait for approval. Never upload live files or change bucket permissions. State what the local test proves and what remains with the storage provider.

See [OWASP file handling guidance](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html).
