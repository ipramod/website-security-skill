# Release review format

Open with **Hold**, **Needs evidence** or **No blocker found in scope**. State the reason in one sentence. Hold for credible unresolved critical or high impact release issues. Use Needs evidence when a material control cannot be verified. Record other release policies separately.

## Scope

Name the local project, release revision or working tree, production profile and components reviewed. State any missing proxy, runtime, dependency or deployment evidence. Distinguish staging evidence from local tests.

## Counts

Use one ID per distinct root cause. Merge duplicate flags from the same cause. Count new confirmed issues discovered during verification. Keep unconfirmed signals, accepted false positives and untested controls outside this table.

| Severity | Found | Fixed | Pending |
|---|---:|---:|---:|
| Critical | 0 | 0 | 0 |
| High | 0 | 0 | 0 |
| Medium | 0 | 0 | 0 |
| Low | 0 | 0 | 0 |

For each row, Found = Fixed + Pending. Fixed requires a reviewed change and a passing check that exercises the relevant behavior. Keep a deferred, risk-accepted, untested or partially addressed issue pending. If credential revocation is part of the fix, code removal alone is insufficient. Record follow-up ownership if known.

## Evidence for each issue

- **ID, severity and state** — Choose severity from demonstrated impact and exposure. Reserve critical for consequences like broad unauthorized control or disclosure of a usable high-privilege secret. High covers substantial data exposure or unauthorized changes. Medium covers meaningful risk with limiting conditions. Low covers limited hardening.
- **Before** — Give a relative file and line or a test name, an affected operation and one plain-English consequence. Do not reproduce sensitive content.
- **Change** — State the proposed or approved edit, expected side effects and rollback. Use precise language about whether it was applied.
- **After** — Record the test name, expected and actual result, and any state assertions. Include failing, skipped and unrelated pre-existing tests. Never invent a run.
- **Remaining work** — Explain who needs to confirm any deployment or operational dependency. Explicitly list signals dismissed with evidence.

## Control coverage

Give each control in the checklist one row with its scope, status and a reference. Use Tested, Reviewed only, Pending, Unknown or Not applicable. Explain every exclusion. Include the date and origin of any dependency evidence. Finish with the next release decision and what would change it.

Keep reports private. The command-line table counts rule and file pairs plus audit packages. Never paste those counts into the confirmed issue table without reconciliation.
