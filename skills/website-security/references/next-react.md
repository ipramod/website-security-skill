# Next.js and React

Read the lockfile and identify App Router, Pages Router, static export or a standalone React client. Record which service actually writes the data. A static front end still depends on its API's authorization policy.

## A download button is only the start

Consider a signed-in customer downloading an invoice. Hiding the button controls the UI. The Route Handler, API route or Server Action must enforce the same decision before returning data or minting a download link.

Use the existing session and policy helpers. In a server-only module, a scoped read can look like this. Adapt names to the application's ORM. The helper must check current membership and permission for this operation.

```ts
import "server-only"

export async function getInvoice(invoiceId: string) {
  const actor = await requireInvoiceReader()
  const invoice = await db.invoice.findFirst({
    where: { id: invoiceId, tenantId: actor.tenantId, customerId: actor.customerId },
    select: { id: true, total: true, currency: true }
  })
  if (!invoice) return null
  return invoice
}
```

- Parse the identifier before use. Keep permission checks inside each server entry point or its mandatory data access helper. Treat form data and hidden fields as user input. For writes, scope the mutation itself and check the affected row count.
- Return the fields the component needs. Inspect serialized props, route JSON, generated pages and metadata. Avoid putting full user or database objects in client component props.
- Check cache keys and response headers. Keep user-specific results out of shared caches, including framework-level data caches. Review the behavior for the installed Next.js version.
- **Verify** with an owner, another customer in the same tenant, a different tenant and a signed-out fixture. Only the owner receives data. Confirm the storage mock was never called for denied requests. Repeat the test after a permitted response has warmed the cache.

## Browser builds

- Treat `NEXT_PUBLIC_*`, `VITE_*` and `REACT_APP_*` as public build inputs. Review values explicitly included through bundler configuration, source maps and HTML too. A publishable ID can be intentional. A private provider token belongs in a server-only integration.
- After moving a private value, rebuild with a synthetic marker and have a local test check generated client assets and serialized page data. If a real credential was distributed, removal from source is only one step. Track revocation and cached release cleanup separately.
- Render ordinary strings with JSX such as `<p>{comment.body}</p>`. For rich text, use a maintained sanitizer configured for the allowed markup. Test editor previews, saved content and server rendering against the same policy.
- For cookie-backed handlers, enforce the framework's CSRF and origin policy. Keep Server Action origin exceptions narrow around trusted proxies. Test normal form submission and a rejected write with no stored change.
- For hosted React apps verify CSP, headers and redirects at the host. For Node deployments check the actual response after middleware and proxy processing. Verify hydration, asset loading, login redirects, errors and external checkout.

## Release checks

Read `package.json` scripts, including pre/post hooks. Only run trusted, isolated project tests. Run the focused component and route tests, then the production build with dummy configuration if it cannot contact live systems. A successful build alone says nothing about authorization.

See [Next.js data security](https://nextjs.org/docs/app/guides/data-security), [environment variables](https://nextjs.org/docs/app/guides/environment-variables) and [React DOM](https://react.dev/reference/react-dom/components/common).
