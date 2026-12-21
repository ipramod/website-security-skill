# PHP, Laravel and Symfony

Identify the actual entry point, PHP SAPI, framework version and production configuration cache. A CLI setting can differ from the PHP-FPM pool serving the application. Keep framework configuration, storage, source and Composer packages outside the public document root.

## PHP

Bind data through PDO. Select sort columns from a fixed application map. Obtain the actor's account from a verified session and enforce the permission for this operation before the read.

```php
$orders = ['date' => 'created_at', 'total' => 'total_cents'];
if (!is_string($sort) || !isset($orders[$sort])) {
    throw new InvalidArgumentException('Unknown sort field');
}
$sql = 'SELECT id, total_cents FROM orders WHERE account_id = :account'
     . ' ORDER BY ' . $orders[$sort] . ' DESC';
$stmt = $pdo->prepare($sql);
$stmt->execute(['account' => $actor->accountId]);
```

- Map validation failures to a safe client error. Verify both allowed sort choices, a rejected key and isolation between two accounts. Never concatenate a raw identifier or sort direction.
- Encode text in an HTML text context with `htmlspecialchars($value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8')`. Validate URLs separately. Use framework serializers for JSON.
- Check `display_errors` and `display_startup_errors` are off in the serving profile. Keep private error logging on, with redaction. Enforce Secure, HttpOnly and an appropriate SameSite policy before starting the session. Rotate session IDs at privilege changes.
- Check `post_max_size`, `upload_max_filesize`, proxy limits and application validation together. Use generated filenames, verified upload handling, protected storage and a permission-checked download handler. Test the case where PHP rejects the body before application validation runs.

## Laravel

- Resolve the deployed values for `APP_ENV` and `APP_DEBUG`. Read environment values in configuration files and use `config()` in application code. Account for cached configuration and long-lived workers. Test a disposable cached build with synthetic values and no secrets.
- Put user routes behind the correct authentication middleware. In a controller using a bound model, call `Gate::authorize('update', $invoice)` before mutation. Scope list queries and nested bindings by current membership too. Test both a permitted update and a peer's denial with unchanged rows.
- Use a Form Request and pass only editable fields such as `$request->safe()->only(['title'])`. Assign ownership, price and role on the server. Prefer Eloquent or query builder bindings to raw expressions.
- Keep CSRF middleware on browser routes. For a provider callback, scope any exception to that specific route and require provider verification plus replay protection. Verify with middleware enabled. Some framework test modes disable CSRF checks.
- Use escaped Blade output, private filesystem disks, file validation and named rate limiters backed by a shared store where needed. Test a queued upload failure and make sure it never becomes downloadable.

## Symfony

- Confirm `APP_ENV=prod`, `APP_DEBUG=0` and that profiler routes are absent in the deployed route set. Check trusted proxies and allowed hosts before enabling secure cookies behind a load balancer.
- Review firewall matching and the first matching `access_control` rule. For object changes use a voter, for example `$this->denyAccessUnlessGranted('EDIT', $invoice)`. Verify the voter supports the actual attribute and object. Test route access, object access and collection scoping separately.
- Use Doctrine parameters for query values, explicit DTO fields for input and serializer groups for output. Keep Twig autoescaping. Use Symfony Forms CSRF protection or an explicit token check for custom forms.
- Apply upload constraints before storing under an application-generated key. Check the rate limiter's storage across workers. Test invalid input, denied access and a normal form with the same production middleware.

Inspect the project's test bootstrap before running a targeted PHPUnit, Pest or functional test. Do not clear production caches or run migrations as part of a review.

See [PHP prepared statements](https://www.php.net/manual/en/security.database.sql-injection.php), [Laravel deployment](https://laravel.com/docs/deployment) and [Symfony voters](https://symfony.com/doc/current/security/voters.html).
