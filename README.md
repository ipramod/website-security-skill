# Website Security Skills

**Build with AI. Secure before you deploy.**

Security skills for Codex, Claude Code, Cursor and other coding agents. Use them to build a feature, review a pull request or check a website before deployment. Each skill guides the agent through the relevant code and tests in your project's own framework.

## Install

Run this from your website project and choose the skills and agents you want.

```sh
npx skills add ipramod/website-security-skills
```

Add `--global` to use them across projects, or `--skill secure-forms` to install just the forms skill.

The skills are Markdown files. Only the optional configuration checker and offline installer need Python. See the [installation guide](docs/installation.md) for manual setup, local testing and the Claude Code plugin.

## Choose a skill

| Skill | What it covers |
|---|---|
| [website-security](skills/website-security/SKILL.md) | Feature reviews, pull requests and release checks |
| [secure-forms](skills/secure-forms/SKILL.md) | Server validation, repeat submissions and email delivery |
| [secure-auth](skills/secure-auth/SKILL.md) | Sign-in, password resets, sessions and roles |
| [secure-api](skills/secure-api/SKILL.md) | Access control, database queries, pagination and rate limits |
| [secure-uploads](skills/secure-uploads/SKILL.md) | File validation, private storage and download permissions |
| [secure-checkout](skills/secure-checkout/SKILL.md) | Payment confirmation, webhook retries and order fulfillment |
| [secure-frontend](skills/secure-frontend/SKILL.md) | HTML rendering, browser storage and caching |
| [secure-deployment](skills/secure-deployment/SKILL.md) | HTTPS, headers, secrets and production settings |
| [secure-supabase](skills/secure-supabase/SKILL.md) | Row-level security, Storage and Edge Functions |
| [secure-firebase](skills/secure-firebase/SKILL.md) | Firestore, Realtime Database and Cloud Storage rules |
| [secure-ai](skills/secure-ai/SKILL.md) | Document access, tool permissions and usage limits |
| [secure-wordpress](skills/secure-wordpress/SKILL.md) | Plugin permissions, form handlers and REST routes |
| [secure-docker](skills/secure-docker/SKILL.md) | Build context, image contents and runtime permissions |

Each skill works independently. For a review, the agent should show proposed changes and wait for approval. For a build request, it should implement the feature and tell you which tests ran.

## Review and verification

- **Pull requests** — [Review the diff](skills/website-security/references/changes.md) and separate new issues from existing ones. [GitHub Actions](docs/installation.md#github-actions) can compare the base and proposed configuration.
- **Regression tests** — [Run the checks](skills/website-security/references/regression.md) against your own test client to verify order privacy and form retries.
- **Local reports** — The [offline checker](docs/checker.md) reads project settings and existing dependency audits. It can export Markdown, JSON or [HTML](docs/checker.md#open-a-report-in-your-browser).
- **Release reviews** — The [checklist](skills/website-security/references/controls.md) covers 24 areas. The [release report](skills/website-security/references/report.md) separates verified fixes, open issues and checks that couldn't run.

Coverage depends on the [code and hosting settings available](skills/website-security/references/site-types.md). These skills don't monitor live traffic or guarantee security.

## Contributing

See the [contribution guide](CONTRIBUTING.md) for writing a skill, changing a rule or adding a regression test. Run both test suites from the repository root.

```sh
python -I -S -m unittest discover -s tests -v
node tests/regression.cjs
```

[What's changed](CHANGELOG.md) · [Report a security issue privately](SECURITY.md) · [MIT license](LICENSE) · [Pramod Kumar](https://ipramod.com/) ([@ipramod](https://github.com/ipramod))
