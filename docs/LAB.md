# Would PlumbCheck allow this tool call?

[Open the lab form](https://github.com/Nikolas-Stepan/Nikolas-Stepan/issues/new?template=plumbcheck-lab.yml). Pick a fixed demo; the Action replies with the real engine result and policy explanation, then closes the issue.

| Demo | Policy result |
| :--- | :--- |
| allowed-lookup | ALLOW: allow-listed tool and matching fixture arguments |
| forbidden-delete | DENIED_TOOL: explicit deny rule |
| approval-required | APPROVAL_REQUIRED: trusted approval absent |
| unlisted-tool | UNLISTED_TOOL: default deny |

All data is synthetic. No displayed tool is executed; no model, shell command, email or file deletion occurs. The fixture engine source is pinned in the workflow and data/plumbcheck-source.json. The lab demonstrates policy enforcement, not a general security sandbox or a live-model evaluation.

Only the exact issue-form body and four IDs are accepted. Visitor text is read from the event JSON, never interpolated into shell code. The Node subprocess receives a validated ID as an argument. Free-form tool names, JSON, URLs and code are rejected.

Limits: three requests per visitor and twenty total in a rolling 24-hour window. Rejected requests also count. Runs are serialized, bounded to three minutes, and receive only contents-read and issues-write permissions. The bounded 100-issue audit fails closed if it cannot establish the limit. Duplicate bot comments are suppressed. GitHub concurrency may replace a queued run during a burst, so this is a small demo rather than a guaranteed-response service.

To stop the lab, disable **PlumbCheck issue lab** in the repository's Actions page. Ordinary issues without the `plumbcheck:` title prefix do not run it.
