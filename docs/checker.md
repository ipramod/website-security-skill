# Offline checker reference

Run a trusted copy with `python -I -S path/to/scripts/review.py PROJECT`. The flags isolate Python's import path and skip site initialization. The checker adds only its own script directory and uses the standard library. Use a stable, isolated working tree. Do not run the copy of the checker supplied by an untrusted pull request.

## Options

| Option | Behavior |
|---|---|
| `--format markdown`, `--format json` or `--format html` | Markdown is the default. Save JSON for a baseline or HTML for a printable report. |
| `--output PATH` | Create a new file. The parent directory must exist. No overwrite. Otherwise write to standard output. |
| `--baseline PATH` | Compare to a complete JSON run on the same project. Use the same checker revision, project root, checkout mode and audit order. |
| `--fail-on critical`, `high`, `medium` or `low` | Return 1 at that priority or higher. An unclassified dependency finding also triggers every enabled threshold. The default `none` only reports. |
| `--tracked-tree` | Assume a fresh checkout with no local-only files. Flag private filenames outside public directories without reading them. This option does not query Git. |
| `--audit PATH` | Read an existing local JSON audit. Repeat for additional reports. No registry requests. |

| Exit | Meaning |
|---|---|
| 0 | The checker completed and no enabled threshold was triggered. The default can return 0 with findings. |
| 1 | The chosen threshold was triggered. |
| 2 | Invalid input, an output error or incomplete coverage. Inspect the diagnostic or coverage gaps. This takes precedence over 1. |

## Rule coverage

The stack list includes hints from SDK dependencies, Compose files, Firebase rules filenames and Supabase configuration. A label helps you choose the right skill. The checker cannot evaluate a database policy, run an emulator or test what an AI tool can do. Use the relevant skill and a local fixture for those checks.

Each configuration rule reports the first matching line per file. A filename-only check has no line number. Verify every occurrence, including settings inherited across files. A match is a reason to check the deployment. Sample settings, intentional public identifiers, conditional branches and production overrides can change the conclusion.

| Rules | Examples of signals |
|---|---|
| `PUBLIC-FILE`, `TRACKED-PRIVATE` | Possible private files under common document roots, or private environment and key filenames in an explicitly declared clean checkout |
| `PUBLIC-ENV`, `CONFIG-SECRET` | Private-looking public variable names and selected credential settings with possible literal values |
| `DEBUG`, `HOSTS`, `CORS` | Explicit debug output, wildcard Django hosts, permissive origin settings |
| `COOKIE-TLS`, `COOKIE-JS` | Explicitly disabled secure cookie transport or session HttpOnly settings |
| `DB-ROLE`, `DB-TLS`, `NODE-TLS` | Common database administrator usernames, disabled database transport protection or Node certificate checks |
| `LISTING`, `BODY-LIMIT`, `BANNER` | Directory indexes, unlimited request bodies, detailed server banners |
| `TLS-LEGACY`, `HSTS` | Explicit old protocol directives or a reset HSTS lifetime |
| `RDS-PUBLIC`, `S3-BLOCK`, `STORAGE`, `CDN-HTTP` | Public database addressing, relaxed bucket blocks, disabled storage encryption or HTTP viewer policies |
| `DEPENDENCY` | A package identified by a supplied audit |

The checker reads simple declarations, one line at a time. It does not evaluate conditions, resolve dynamic values, infer missing protections, parse every server directive or model infrastructure. It does not inspect repository history. Ordinary development environment templates are checked for secret patterns. Explicit production templates such as `.env.production.example` also receive configuration checks.

## Files and privacy

- Reads common JS, TS, HTML, Vue, Svelte, Astro, Liquid, Twig, PHP, Python, server and infrastructure configuration files, selected manifests and environment templates. Stack labels come from file and dependency hints. Recognizing a framework does not imply full coverage. See [stack.py](../skills/website-security/scripts/stack.py) for file selection and [policy.py](../skills/website-security/scripts/policy.py) for the rules.
- Skips real `.env` and `.env.*` contents except template suffixes, `wp-config.php`, selected private key filenames, links and Windows junctions. Public paths are inferred from `public`, `public_html`, `wwwroot`, `htdocs`, `webroot` and `static` below the project root. Point it at the parent project. Custom document roots require separate review.
- Skips dependency folders, common build outputs, agent folders and VCS metadata. The [walker's exclusion list](../skills/website-security/scripts/review.py) is fixed. It doesn't consult `.gitignore` and may read untracked source. Test bundled assets separately using dummy values.
- Requires UTF-8 text. Individual source files are limited to 1 MiB. Per run, the walker allows 25,000 eligible files, 128 MiB of source and 150,000 directory entries. Reaching a limit or failing to read an eligible file leaves a coverage gap. Normal exclusions and skipped links are outside coverage.
- Reports contain relative paths, line numbers and affected package names. They omit source excerpts and matched values. Sensitive filenames can still disclose information. Use a private output directory and review access before sharing. The offline checker has no telemetry. An agent using the report may send context to its provider.

## Dependency evidence

Supply reports from the same dependency snapshot as the application. Record how and when each was produced. Tools that create audits may contact registries or resolve packages. Do that separately in an approved environment.

| Producer | Accepted input | Handling |
|---|---|---|
| [npm audit](https://docs.npmjs.com/cli/v11/commands/npm-audit/) | JSON with `auditReportVersion` 2 and a `vulnerabilities` map | One row per package. Moderate maps to medium and info to low. |
| [Composer audit](https://getcomposer.org/doc/03-cli.md#audit) | JSON with an `advisories` map or empty array | Highest reported severity for each package. Missing severity requires review. Ignored advisories require separate assessment. |
| [pip-audit](https://github.com/pypa/pip-audit) | Nonempty list of package objects or a `dependencies` list with names, versions and `vulns` | Affected packages require review. Skipped packages make the import incomplete. |

Unknown formats and incomplete inputs can produce exit 2. The import does not establish report authenticity, scan date, lockfile identity, exploitability or coverage of every package. Compare affected versions and advisory IDs in the original evidence.

## Open a report in your browser

Run these commands from this repository, with your website in `../my-website`. Choose new output filenames in a private folder outside the website. The first command saves the starting point. Run the second after you change the settings.

```sh
python -I -S skills/website-security/scripts/review.py ../my-website --format json --output ../before.json
python -I -S skills/website-security/scripts/review.py ../my-website --baseline ../before.json --format html --output ../after.html
```

Open `../after.html` directly. The page needs no server, scripts or internet connection. Omit `--baseline ../before.json` for a single review. Output permissions on Windows depend on the parent directory. Keep both files out of version control.

If the checker could not read a file, resolve the coverage gap before comparing counts. An incomplete run exits with code 2 even when it wrote a report.

## Reading a comparison

The identity of a flag is its rule and relative path, independent of line number. Dependency identity includes the report position, tool and package name. A changed severity moves a package between priority rows. A rename looks like one disappeared flag and one new one. Verify the same project and service ordering yourself.

A flag can disappear because a file moved, an exclusion applied or the setting became dynamic. Confirm the intended behavior with an independent test before marking it fixed. A review with gaps cannot serve as a baseline.
