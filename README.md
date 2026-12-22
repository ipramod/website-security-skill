# Website Security Skills

**Build with AI. Secure before you deploy.**

Thirteen security skills for Codex, Claude Code, Cursor and other coding agents. Use them to build a feature, review a pull request or check a site before launch.

When I review a private download, I want to know two things. Can the customer open their invoice? What happens when a different customer asks for the same file?

These skills give your agent specific cases like that to test in your project's own framework.

## Try the demo

[Download the ZIP](https://github.com/ipramod/website-security-skill/archive/refs/heads/master.zip), extract it and open [examples/demo/index.html](examples/demo/index.html) in your browser. No server, account or package install is needed.

Alice opens her orders. Bob signs in next and sees Alice's order number. In the second example, a customer retries a booking and the site queues two emails. Click **Apply the sample fixes and rerun** to see which tests catch each mistake.

| Local demo | Before | After |
|---|---:|---:|
| Customers see only their own orders | 2 of 3 passed | 3 of 3 passed |
| Retrying a booking queues one email | 2 of 4 passed | 4 of 4 passed |

The demo uses fictional records in memory. You can [reuse the checks](skills/website-security/references/regression.md) with your own test client.

## Install

Run this from your website project and choose the skills and agents you want.

```sh
npx skills add ipramod/website-security-skill
```

Add `--global` to use them across projects, or `--skill secure-forms` to install just the forms skill.

The skills are Markdown files. Only the optional configuration checker and offline installer need Python. See the [installation guide](docs/installation.md) for manual setup, local testing and the Claude Code plugin.

## Try it on your site

> Review my contact form. If the server saves an enquiry but the customer loses their connection, will tapping Submit again send a second email? Show me the fix before editing.

There are two places to check. The server might save the enquiry twice. The mail worker might also send the same notification twice, even when the database has only one enquiry.

[Walk through the retry test](examples/contact-form.md) or [see how to keep customer orders private](examples/private-orders.md).

## Choose a skill

| Skill | Example request |
|---|---|
| [website-security](skills/website-security/SKILL.md) | Review this site before launch. What should I fix first? |
| [secure-forms](skills/secure-forms/SKILL.md) | Add a contact form to my HTML site and handle failed submissions. |
| [secure-auth](skills/secure-auth/SKILL.md) | Make password reset links expire after one use. |
| [secure-api](skills/secure-api/SKILL.md) | Check that customers see only their own orders, including on page two. |
| [secure-uploads](skills/secure-uploads/SKILL.md) | Let applicants upload a CV. Only the hiring team assigned to the role can download it. |
| [secure-checkout](skills/secure-checkout/SKILL.md) | Test what happens if the payment provider sends the same event twice. |
| [secure-frontend](skills/secure-frontend/SKILL.md) | Keep draft articles out of the public cache. |
| [secure-deployment](skills/secure-deployment/SKILL.md) | Set up security headers without breaking sign-in or checkout. |
| [secure-supabase](skills/secure-supabase/SKILL.md) | Can someone still download team invoices after leaving the team? |
| [secure-firebase](skills/secure-firebase/SKILL.md) | Test our Firestore rules with two customers in the emulator. |
| [secure-ai](skills/secure-ai/SKILL.md) | Let our assistant draft a reply. Ask me before sending it. |
| [secure-wordpress](skills/secure-wordpress/SKILL.md) | Let authors edit their own events from the dashboard and the REST API. |
| [secure-docker](skills/secure-docker/SKILL.md) | Can our web container start without root access and still process uploads? |

Each skill works independently. For a review, the agent should show proposed changes and wait for approval. For a build request, it should implement the feature and tell you which tests ran.

## Before you ship

The [release checklist](skills/website-security/references/controls.md) covers 24 areas. The [report](skills/website-security/references/report.md) separates verified fixes from open issues and checks the agent couldn't run.

The [offline checker](docs/checker.md) compares configuration changes and reads existing dependency audits. You can also [run it on pull requests](docs/installation.md#github-actions). For a code review, ask the agent to [separate changes in the pull request from existing issues](skills/website-security/references/changes.md).

To see an HTML report, run this command from the repository with Python 3.10 or newer.

```sh
python -I -S examples/demo.py
```

Open `security-demo.html` in your browser. The demo checks a temporary Django settings file twice. Two warnings disappear and one cookie setting still needs work. The command leaves your website alone and refuses to overwrite an existing report. You can also [read the sample comparison](examples/comparison.md) on GitHub.

Coverage depends on the [code and hosting settings available](skills/website-security/references/site-types.md). For example, an agent reviewing a static page can see where a form submits. It needs the receiving service's code or test results to verify what happens next. These skills don't monitor live traffic or guarantee security.

## Contributing

If you've had to fix the same mistake twice, it might make a useful test. The [contribution guide](CONTRIBUTING.md) explains how to share a small example with fictional data.

```sh
python -I -S -m unittest discover -s tests -v
node tests/regression.cjs
```

[What's changed](CHANGELOG.md) · [Report a security issue privately](SECURITY.md) · [MIT license](LICENSE) · [Pramod Kumar](https://ipramod.com/) ([@ipramod](https://github.com/ipramod))
