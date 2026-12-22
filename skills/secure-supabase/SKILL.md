---
name: secure-supabase
description: Build or review Supabase Auth, Postgres row level security, Data API access, private Storage buckets and Edge Functions. Use when adding a table, sharing records across a team or changing who can read or update a row or file.
---

# Supabase access policies

A customer can see one invoice on the page. Which invoices could the database return to that customer's session? Start with the query the page actually makes, including any view or function behind it.

Read the migrations, client setup and tests. Find the table grants, row level security (RLS) policies, storage rules and server functions involved. Mark anything configured only in the dashboard as unknown. Keep this work local. Never link a project, read a live key or push a migration.

## Follow the session

- Identify the key and the user session separately. A publishable or legacy `anon` key identifies the client application. Derive identity from a verified session. Keep secret and legacy `service_role` keys on the server.
- In an Edge Function, check the caller and their right to perform this operation before using a privileged client. Prefer a user-scoped client when ordinary policies cover the request.
- For a team, look up current membership and role. A user-editable profile field cannot grant access. If the app uses claims, account for the interval between removing a role and refreshing a token.

## Write the smallest policy that matches the feature

Check grants as well as RLS on every exposed table. Read the existing policies together. Two permissive policies for the same action can let either condition through. Review views and privileged functions separately, including who can execute them and how they resolve object names.

For a private draft owned by one person, an update policy might look like this in a local migration.

```sql
create policy "Owners can edit their own drafts"
on public.drafts for update to authenticated
using (owner_id = (select auth.uid()))
with check (owner_id = (select auth.uid()));
```

`using` checks the row being edited. `with check` applies to the proposed row, so this edit cannot hand the draft to somebody else. Check that RLS is enabled and the owner has the required SELECT policy and grants. Limit which columns the client can change. A shared draft needs a separate membership rule.

## Follow the file too

Use a private bucket for a customer's PDF. Check policies on `storage.objects` for the bucket and the allowed object path. Test listing and downloading separately. Review the permissions used for replace, move and delete. Decide how long an issued link may keep working after a member leaves. Use an authenticated download path when access must stop immediately.

## Run the policy tests

Use a disposable local database with synthetic records. Run the project's existing pgTAP suite with `supabase test db` only after confirming the local target and reviewing its setup. Run assertions as the client roles. Reserve admin access for fixture setup and checking final state.

| Session | What to verify |
|---|---|
| Draft owner | The owner can read and edit the draft. A change of owner fails. |
| Second customer | List results omit the draft. An update leaves the original row unchanged, even if the call returns no error. |
| Signed out | No private row, count or file is returned. |
| Removed team member | The next team query and request for a new download link both fail to disclose the file. |

For a review, show the affected policy, the proposed migration and a rollback plan before editing. For an approved change, keep the regression test with the migration. Report the roles tested and any dashboard settings still unverified.

[Row security](https://supabase.com/docs/guides/database/postgres/row-level-security) · [Storage policies](https://supabase.com/docs/guides/storage/security/access-control) · [Local tests](https://supabase.com/docs/guides/local-development/testing/overview)
