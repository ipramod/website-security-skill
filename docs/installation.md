# Installation

Choose one installation method. Review the skills before using them with private code, and keep the files and reports outside the site's public directory.

## Skills CLI

To try a local copy, put `website-security-skills` alongside your website project. From the website directory, list the available skills, then install the ones you want. The [Skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) may need internet access on first use.

```sh
npx skills add ../website-security-skills --list
npx skills add ../website-security-skills
```

To install from GitHub for all your projects, choose the command for your agent.

```sh
npx skills add ipramod/website-security-skills --global --agent codex
npx skills add ipramod/website-security-skills --global --agent claude-code
npx skills add ipramod/website-security-skills --global --agent cursor
```

## Manual copy

Copy the selected directory from [skills](../skills) into the relevant project folder. Keep the directory name, `SKILL.md`, any references and the [MIT license](../LICENSE) together. To install the whole set, copy the contents of `skills/`. Avoid adding an extra directory level.

| Agent | Project folder | Example entry point |
|---|---|---|
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/` | `.agents/skills/secure-api/SKILL.md` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `.claude/skills/secure-api/SKILL.md` |
| [Cursor](https://cursor.com/docs/context/skills) | `.cursor/skills/` | `.cursor/skills/secure-api/SKILL.md` |

A compatible agent can use the Markdown directly. Each specialist includes its full instructions. The general skill includes extra guides under `references/`, the Python checker and two [JavaScript regression tests](../skills/website-security/references/regression.md). You can use the skills without running any scripts.

## Offline installer

If Python 3.10 or newer is already available, the bundled installer automates the manual copy. Run from this repository. Choose the line you need and replace `../my-website` with the existing project directory.

```sh
python -I -S install.py --list
python -I -S install.py ../my-website --agent codex
python -I -S install.py ../my-website --agent claude --skill secure-auth --skill secure-api
python -I -S install.py ../my-website --agent cursor --skill secure-forms
```

Without `--skill` the installer copies every skill. It checks for existing folders before copying and refuses to overwrite them. Compare changes with local edits before updating an installation.

## Claude Code plugin

To install all the skills as [one plugin](../.claude-plugin/marketplace.json), run these commands in Claude Code.

```text
/plugin marketplace add ipramod/website-security-skills
/plugin install website-security@ipramod-skills
```

Use `/website-security:secure-forms` for the plugin's forms skill. A direct skill installation uses `/secure-forms` in Claude Code. For local testing, start Claude Code from a development project with `claude --plugin-dir ../website-security-skills`.

## Check that your agent can use the skill

Open your website project and invoke `$secure-forms` in Codex or `/secure-forms` in Claude Code for a direct installation.

> Review my contact form. Where does the submission go, and what happens if the page times out after I click Submit?

Look for the endpoint in the answer. If the agent can't see the receiving service, it should explain what remains unverified. If the skill doesn't appear, check the folder and skill name against the table above.

## GitHub Actions

The [website workflow](website-security.yml) checks configuration changes on pull requests. Commit the `website-security/scripts` directory to the website repository so the runner can load the checker from the base branch.

1. Put a reviewed copy of the general skill under `.agents/skills/website-security/` in the website repository and merge it into the base branch first. If you use another location, adjust the `checker` path in the workflow.
2. Copy [website-security.yml](website-security.yml) into the website's `.github/workflows/` directory.
3. Open a test pull request. Check the summary and the job result. Set a required branch check if the team wants to block merging on failure.

The workflow runs the base commit's checker twice. It saves a JSON baseline from the base website in the runner's temporary directory, then checks the proposed merge against it. The job summary shows new flags, current flags and those that disappeared. A file rename can affect these counts. Inspect the diff before deciding what changed.

Any current high or critical flag fails the job, including one that was already present. An incomplete review of either checkout also fails the job. If the base project has no supported files yet, run the checker on the proposed site alone until a baseline is available.

The workflow uses a read-only repository token. It makes no model calls and does not run website scripts. Protect changes to workflow and checker files. Anyone who can read the job summary can see relative file paths.

This repository's [own workflow](../.github/workflows/tests.yml) tests the installer, checker and JavaScript regression helpers.
