# Contributing

A useful contribution can be as small as a case we missed. Suppose a customer can see only their own orders on page one, but page two uses a different query. A test with two customers and a second page is enough to explain the problem.

Use invented data and a local fixture. If the issue affects a real deployment or exposes private information, [report it privately](SECURITY.md).

## Changing a skill

Start with a task a developer would actually ask for. Show where the application makes the decision and how to check the result. Include a permitted action as well as a refused one. If verification needs a provider account, explain which part can be tested locally and what the owner still needs to confirm.

For a new skill, include `SKILL.md` and `agents/openai.yaml` in its folder. Make it usable on its own. Add it to the [README](README.md) and the [main skill](skills/website-security/SKILL.md). The installer finds skill folders automatically.

## Changing the checker

Add a small fixture that should raise a flag and another that should pass. Use a dummy marker to check that reports omit source values. If the rule depends on a framework version or a server setting, say so in the [checker guide](docs/checker.md).

## Before opening a pull request

From the repository root, run the Python tests with Python 3.10 or later. The demo tests use Node.js 20 or later. Neither command installs packages.

```sh
python -I -S -B -m unittest discover -s tests -v
node tests/regression.cjs
```

For a change to the preview, open [the local demo](examples/demo/index.html), apply the sample fixes and reset it. The same failures should return. For a report change, run `python -I -S examples/demo.py` with a new `--output` path and check the result in a browser.

Tell us which case you added, how you tested it and what you couldn't run. Leave private reports, tokens and real customer records out of the pull request.
