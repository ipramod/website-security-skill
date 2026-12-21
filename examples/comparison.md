# Website security review

**Local configuration checks**

**Detected stack** Django, Python

**Files read** 1 / **Private files skipped** 0 / **Links skipped** 0

**Dependency evidence** Unknown. No audit supplied.

Each configuration rule shows its first match per file. Check all related settings.

These flags need context. Authorization, data handling and runtime behavior still need tests.

| Priority | Before | New | No longer flagged | Current |
|---|---:|---:|---:|---:|
| Critical | 0 | 0 | 0 | 0 |
| High | 3 | 0 | 2 | 1 |
| Medium | 0 | 0 | 0 | 0 |
| Low | 0 | 0 | 0 | 0 |
| Review | 0 | 0 | 0 | 0 |

A missing flag still needs a regression test. Renames can appear as a removal and addition.

## Verify these changes

- DEBUG in `settings/production.py`
- HOSTS in `settings/production.py`

## Current flags

- **High / COOKIE-TLS** `settings/production.py:3` Secure cookie transport is disabled. Enable Secure on HTTPS and verify login behind the proxy.
