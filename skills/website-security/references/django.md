# Python, Django and Django REST Framework

Identify the settings module used by the release command, including imports, environment parsing, workers, WSGI or ASGI entry points and the TLS proxy. Verify actual booleans. In Python, `bool("False")` is true.

## Settings and sessions

For a production-only profile behind working HTTPS, start with explicit settings. Replace the hostname with one the deployment actually serves.

```python
DEBUG = False
ALLOWED_HOSTS = ["app.example.org"]
SESSION_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_SECURE = True
```

- Load `SECRET_KEY` from the application's existing runtime secret provider. No development fallback in production. Plan rotation with account sessions, reset links and token lifetimes in mind.
- Check `SecurityMiddleware`, `CsrfViewMiddleware` and session/authentication middleware ordering. Limit `CSRF_TRUSTED_ORIGINS` to required origins. Use `SECURE_PROXY_SSL_HEADER` only if the trusted proxy reliably removes client-supplied values and sets the correct scheme. Check redirects for loops.
- Run `python manage.py check --deploy --settings=<production_module>` only in an isolated, trusted environment with safe dummy configuration. Replace the placeholder. Django startup can run application code. Review each warning against the real proxy and deployment.
- Test with `Client(enforce_csrf_checks=True)` for cookie writes. An accepted request must change the intended record. A denied write must leave it unchanged. Check for a usable CSRF token in the legitimate UI before changing cookie visibility.

## Data access

Use the ORM to constrain both the collection and the object. In DRF, object permissions alone do not filter list responses. Example for a service where membership and a permission to read invoices are required.

```python
class InvoiceViewSet(ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticated, CanReadInvoices]
    serializer_class = InvoiceSummarySerializer

    def get_queryset(self):
        membership = require_current_membership(self.request.user)
        return Invoice.objects.filter(account_id=membership.account_id)
```

The application-specific permission must cover list access. Scope individual ownership too if users cannot see every invoice in the account. Keep serializer fields explicit. On writes, derive owner and account on the server and scope related fields. For custom lookups, preserve object permission checks.

- Test anonymous, authorized, same-account restricted, cross-account and revoked-member fixtures for list, detail, export and update. Check counts and related objects, not just HTTP status.
- Use bound placeholders with `cursor.execute(sql, params)` when raw SQL is necessary. Choose dynamic identifiers from fixed maps. Keep template autoescaping enabled and review trusted HTML boundaries.
- Avoid treating an upload's declared content type as proof. Limit request bytes upstream and decoded size during processing. Use private media storage and authorize downloads. Test an interrupted upload and a user from a different account.
- Use shared throttling where needed. DRF throttling is a traffic policy, and concurrency can affect exact counts. Use atomic application controls for hard financial or message quotas. Verify with a fake clock and mocked provider.
- For other Python frameworks, identify production debug and reloader settings, dependency injection for authorization, template autoescape, typed input, ORM sessions and proxy trust. Preserve the same behavior tests.

Read test settings and fixtures first. Use an isolated database and the project's focused test command, followed by the relevant suite. A settings check cannot verify permissions.

See [Django deployment checklist](https://docs.djangoproject.com/en/stable/howto/deployment/checklist/), [DRF permissions](https://www.django-rest-framework.org/api-guide/permissions/) and [DRF throttling](https://www.django-rest-framework.org/api-guide/throttling/).
