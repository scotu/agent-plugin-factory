---
name: setup-pstack
description: Configure pstack role preferences and verification for Codex or Pi.
disable-model-invocation: true
---

# Setup pstack

Read the [economy policy](../../docs/economy.md) and the [Codex](../../docs/codex.md) or [Pi](../../docs/pi.md) adapter. Check the current host’s available models and delegation tools. Use inheritance if the host does not expose a choice.

1. Read the existing project preference file at `.agents/pstack-models.md` or the personal file at `~/.agents/pstack-models.md`. Project preferences take precedence.
2. Ask for the desired scope, budget and role overrides. Use small, medium or large for the reasoning budget. Keep existing preferences unless explicitly changed. Show the proposed changes and ask for confirmation.
3. Save one line per role in Markdown, using the role name followed by a colon and a supported model or `inherit-parent`. Use roles for implementation, investigation, verification, arena runners and interrogate reviewer. Record the budget separately. List at most two default arena runners and one reviewer. Never persist credentials.
4. Read back the file and verify that the host can use the preferences. Report unsupported settings. The economy policy still governs worker counts.
5. Offer the project verification and formal verification skills for missing checks.
