# Contributing

A single missing test can make a useful contribution. If page two of an order history uses a different query from page one, test both pages with two customers. Each customer should see only their own orders.

Use invented data and a local fixture. If the issue affects a real deployment or exposes private information, [report it privately](SECURITY.md).

## Changing a skill

Start with a task a developer would actually ask for. Show where the application makes the decision and how to check the result. Include a permitted action as well as a refused one. If verification needs a provider account, explain which part can be tested locally and what the owner still needs to confirm.

For a new skill, include `SKILL.md` and `agents/openai.yaml` in its folder. Make it usable on its own. Add it to the [README](README.md) and the [main skill](skills/website-security/SKILL.md). The installer finds skill folders automatically.

## Changing the checker

Add a small fixture that should raise a flag and another that should pass. Use a dummy marker to check that reports omit source values. If the rule depends on a framework version or a server setting, say so in the [checker guide](docs/checker.md).

## Before opening a pull request

From the repository root, run the checker and installer tests with Python 3.10 or later and the regression tests with Node.js 20 or later. Neither command installs packages.

```sh
python -I -S -B -m unittest discover -s tests -v
node tests/regression.cjs
```

For a report change, [generate an HTML report](docs/checker.md#open-a-report-in-your-browser) from a local test project. Check the output for missing findings, private values and unescaped filenames.

In the pull request, describe the case you added, how you tested it and what you couldn't run. Leave out private reports, tokens and real customer records.
