"""Build the shared Codex and Pi catalog from Cursor pstack."""
import json
import re
import shutil

from plugins.pstack.shared.portable import adapt_worktrees
from pathlib import Path


PRINCIPLES = ("encode-lessons-in-structure", "laziness-protocol", "prove-it-works",
              "redesign-from-first-principles", "separate-before-serializing-shared-state")


def replace(text, start, end, replacement):
    """Fail on upstream structural changes instead of silently dropping instructions."""
    first = text.index(start)
    last = text.index(end, first)
    return text[:first] + replacement + text[last:]


def port(src, out, ctx):
    ctx.version = json.loads((src / "plugin.json").read_text())["version"]
    shutil.copy2(src / "LICENSE", out)
    docs = out / "docs"
    docs.mkdir()
    for name in PRINCIPLES:
        source = src / "skills" / f"principle-{name}" / "SKILL.md"
        shutil.copy2(source, docs / f"{name}.md")
    for adapter in ("codex", "pi", "economy"):
        shutil.copy2(ctx.here / f"{adapter}.md", docs)
    shutil.copytree(src / "skills", out / "skills", ignore=shutil.ignore_patterns("node_modules", ".DS_Store"))
    for agent in (src / "agents").glob("*.md"):
        shutil.copy2(agent, docs)
    for dest in sorted((out / "skills").iterdir()):
        name = dest.name
        skill = dest / "SKILL.md"
        text = skill.read_text()
        if name in {"arena", "no-prose", "statechart"}:
            text = text.replace("disable-model-invocation: true\n", "")
        if name == "statechart":
            text = text.replace("# Statechart", "# Statechart\n\nUse trusted inputs only. Lean elaborates package code and the worker imports the view as executable code.", 1)
        elif name in {"arena", "no-prose", "poteto-mode", "swarm", "interrogate", "recall", "automate-me", "no-comments", "show-me-your-work", "how", "maintain-verification-skill", "make-bot-ui"}:
            text = text.replace("\n---\n", "\n---\n\nRead [pstack economy](../../docs/economy.md) and the [Codex](../../docs/codex.md) or [Pi](../../docs/pi.md) adapter for the current host before dispatch.\n", 1)
        if name == "arena":
            text = text.replace("the Laziness Protocol", "[the Laziness Protocol](../../docs/laziness-protocol.md)")
            text = replace(text, "3. Pick the runners", "4. Give each", "3. Choose runners using the host adapter and economy policy.\n")
            text = replace(text, "Spawn all N", "If a candidate", "Dispatch the same brief and shared grounding to each runner with a distinct output directory. Ask for the artifact and a short rationale including rejected alternatives. Wait for all results.\n\n")
            text = replace(text, "After all Phase B", "## Phase D", "Apply the economy judging rule. If a separate judge is authorized, give it read-only access to the artifacts and rubric. Ask for scores and a recommended base.\n\n")
        if name == "no-prose":
            text = text.replace("Audit every run's raw transcript", "Audit each run's available tool records")
            text = text.replace("../poteto-mode/playbooks/eval.md", "../../docs/eval.md").replace(" of the **poteto-mode** skill", "")
            text = text.replace(".cursor/rules/**`, `.cursor/skills/**", ".agents/skills/**`, `.pi/skills/**")
            text = text.replace("Run 3 fresh isolated replicates per condition", "Run one isolated trial per condition (three replicates with wider approval)")
            text = text.replace("plus a separate judge model from another vendor", "and the Eval playbook's judging rule")
            text = text.replace("replicate spreads", "replicate spreads when repeated")
            text = text.replace("Delete every doc, rule, or skill that fails", "With verified evidence, prune only in-scope prose that fails")
        for principle in PRINCIPLES:
            text = text.replace(f"**{principle}** principle skill", f"[{principle}](../../docs/{principle}.md)")
            text = text.replace(f"**principle-{principle}** skill", f"[{principle}](../../docs/{principle}.md)")
        if name == "setup-pstack":
            text = (ctx.here / "setup.md").read_text()
        elif name == "make-bot-ui":
            text = (ctx.here / "make-bot-ui.md").read_text()
        skill.write_text(adapt(name, text).rstrip() + "\n")
        if "disable-model-invocation: true" in text:
            # Keep explicit invocation for upstream opt-in workflows.
            (dest / "agents").mkdir(exist_ok=True)
            (dest / "agents/openai.yaml").write_text("policy:\n  allow_implicit_invocation: false\n")
    worker = out / "skills/poteto-mode/worker.md"
    if worker.exists():
        worker.write_text("Follow the host’s permissions and the operator’s scope. External writes require authorization.\n\n" + worker.read_text())
    for reference in (out / "skills/poteto-help/references").glob("*.md"):
        text = reference.read_text().replace("`/loop`", "the available watcher").replace("/loop until done", "work until the checks pass")
        reference.write_text(text)
    if (out / "skills/poteto-mode/SKILL.md").exists():
        adapt_playbooks(out / "skills/poteto-mode/playbooks")
    playbook = (src / "skills/poteto-mode/playbooks/eval.md").read_text()
    playbook = replace(playbook, "4. **Spawn", "7. **Read", """4. Run each preregistered condition in an isolated directory using the same model and prompt per task. Apply the economy policy. If variance could change the decision, seek approval for repeats and report spread. Treat noisy differences as inconclusive.
5. Grade deterministic checks first. For subjective scores use the economy judging rule. Blind graders to the model and condition. Give them only sanitized outputs and the rubric.
6. Verify actual file reads and contamination from the run-specific evidence described by the adapter. Report leaks, dropouts and missing evidence before any per-protocol analysis. Report all assigned runs.
""")
    playbook = playbook.replace("Compare to the judge", "If a judge ran, compare to the judge")
    adapt_worktrees(out, ctx.target)
    (docs / "eval.md").write_text(playbook)
    (out / "skills/poteto-mode/playbooks/eval.md").write_text(playbook)


def adapt(name, text):
    if name == "swarm":
        text = replace(text, "3. Pick the worker", "4. Give each", "3. Apply the economy policy. Use one worker per distinct slice or arm. Ask for approval before racing identical briefs. Choose supported models via the adapter.\n")
        text = replace(text, "Spawn all N", "Every brief", "Dispatch authorized workers through the host adapter. Isolate writes in separate worktrees at the requested revision. If delegation is unavailable, process slices sequentially and disclose the limitation.\n\n")
    elif name == "interrogate":
        text = replace(text, "Run Phase A", "> Break", "Use one independent reviewer with a different supported model when possible. Ask before adding reviewers. Give each the scope and intent below. If unavailable, do a local review and label it as such.\n\n")
    elif name == "how":
        text = replace(text, "Spawn one Task", "> You are", "Use one authorized read-only investigator or follow the brief yourself. Give it the user’s question and this brief:\n\n")
    elif name == "no-comments":
        text = replace(text, "1. Spawn", "2. Inspect", "1. Read [the comment review brief](../../docs/comment-sicko.md). Give one authorized reviewer the scope and brief, or apply it directly. Keep edits inside the requested scope.\n")
    elif name == "recall":
        text = replace(text, "Transcripts live", "1. Classify", "Use the adapter’s workspace-scoped records. If unavailable, use supplied history and live state and name the gap.\n\n")
        text = replace(text, "3. Fan out", "5. Verify", "3. Search the scoped records by topic and time. Split disjoint time ranges only with delegation permission. Cite paths or session IDs.\n4. Check relevant shared records only where authorized and available. Report missing sources.\n")
    elif name == "automate-me":
        text = replace(text, "Locate the active", "- Response preferences", "Read only authorized records from the current workspace using the adapter. Use the current conversation and direct questions when history is unavailable. Divide distinct time ranges only when delegation is authorized. Look for:\n\n")
        text = text.replace("Cursor's built-in `create-skill`", "the authoring-a-skill playbook").replace("Use the `AskQuestion` tool", "Use the host’s question tool or ask in chat")
    elif name == "show-me-your-work":
        text = replace(text, "At the end of the run", "- Check that every", "Check the log against this run’s available tool records and evidence. Flag gaps.\n\n")
        text = replace(text, "Before handing back,", "- Decisions logged", "Request approval for a separate reviewer. Use another supported model if possible. Without a reviewer, report the audit as self-reviewed. Check for:\n\n")
    elif name == "poteto-mode":
        text = replace(text, "## Autonomy", "## Writing the reply", """## Autonomy

Respect the operator’s scope and host permissions. Ask before irreversible actions or external writes unless already authorized. Use available tools and disclose missing evidence.

## Subagents

Use the host adapter and economy policy. Read [the worker brief](worker.md) and pass its absolute path with the task. Use the configured role or inherit the parent model. Divide independent work by scope. Keep writes isolated and review each result. If delegation is unavailable, do the work locally and report the limitation.

""")
        text = text.replace("a Task subagent or a Project worker", "a worker or reviewer")
        text = text.replace("`/deslop` from the `cursor-team-kit` plugin", "review the diff for unnecessary changes")
        text = text.replace("`control-ui` or `control-cli` from `cursor-team-kit`", "the project’s available UI or CLI driver")
        text = text.replace("not Cursor's built-in babysit skill", "using the configured forge")
    elif name == "poteto-help":
        text = replace(text, "Check the state", "## Pick a skill", """Use the host adapter for invocation. Start with `poteto-mode` for a task or `setup-pstack` for optional role preferences. Check for a project verification skill before promising a live proof. Use the current session’s available tools.

""")
        text = replace(text, "Not in pstack:", "## Playbooks", "Use the host’s available tools for scheduling, UI checks and skill authoring.\n\n")
        text = text.replace("mention once that a Custom Mode keeps it on", "explain how to invoke it again for a new task")
        text = text.replace("https://github.com/cursor/plugins/blob/main/pstack/", "https://github.com/scotu/pstack-agents/blob/main/")
        text = text.replace("a Grok Bot over a webhook", "a bot through an existing webhook")
        text = re.sub(r"^\| The mode stopped applying.*", "| The mode stopped applying | Invoke the mode at the start of each new task using the host adapter. |", text, flags=re.M)
        text = text.replace("as cloud agents", "in isolated worktrees")
        text = text.replace(", or run them in isolated worktrees, which each get their own machine", "")
        text = re.sub(r"^\| A skill didn't load.*", "| A skill didn’t load | Invoke it explicitly using the host adapter. |", text, flags=re.M)
        text = text.replace("Use the host adapter for invocation.", "Use the [Codex](../../docs/codex.md) or [Pi](../../docs/pi.md) adapter for invocation. Convert slash examples to the host syntax.")
        text = re.sub(r"^.*(?:Cursor's|\[Guide page|\[guide page).*\n", "", text, flags=re.M)

    elif name == "ketchup":
        text = text.replace("a chart or diagram from `/visualize`", "a chart drawn from measured data")
        text = text.replace("a `/visualize` chart for numbers", "a Mermaid chart for numbers or a short numeric summary if charts are unavailable")
        text = text.replace("Embed screenshots and videos inline when the change is visible, not only as links.", "Embed available screenshots and videos where supported. Otherwise attach the file or provide its path.")
    elif name == "ketchup-video":
        text = text.replace("the embedded video", "the video embedded where supported, otherwise attached or linked by path")
        text = text.replace("Before you embed the video", "Before you share the video")
    elif name == "teach":
        text = replace(text, "reach for the image-generation", "A single simple point", "use a generated illustration when available. Otherwise use a labeled Mermaid or text diagram, or an annotated screenshot from the actual application. Build it up one step at a time. ")
    text = text.replace(".cursor/skills/", ".agents/skills/")
    text = text.replace("`AskQuestion`", "the host’s question tool or a direct question")
    text = text.replace("the todolist tool", "the available planning tool or a checklist")
    text = text.replace("the control skill", "the available project driver")
    text = text.replace("the `poteto-agent`", "the worker")
    text = text.replace("every `poteto-agent` prompt", "every worker prompt")
    return text


def adapt_playbooks(folder):
    for path in folder.glob("*.md"):
        text = path.read_text()
        if path.stem == "session-pickup":
            text = replace(text, "1. Locate the prior", "2. Reconstruct", "1. Read the prior trail from the current workspace’s authorized session, a supplied transcript or a pushed branch. Start with the latest decisions.\n")
        elif path.stem == "autonomous-run":
            text = replace(text, "2. Pick the wake", "3. Each iteration", "2. Use an available event watcher for CI or a merge. Without one, wait in the foreground or checkpoint and report the pending event. Ask before repeated polling.\n")
        elif path.stem == "autopilot-full":
            text = replace(text, "   On the operator's go, arm", "7. **Stand down", "   Audit when owners report or the operator asks. Use an event watcher if available. Get approval for periodic checks.\n")
            text = text.replace("a Cursor cloud agent", "an authorized worker in a separate worktree")
        elif path.stem == "authoring-a-skill":
            text = replace(text, "1. Use the", "2.", "1. Author a project skill under `.agents/skills/<name>/SKILL.md` with matching name and a clear trigger description.\n")
        text = re.sub(r" \(default `claude-[^`]+`\)", "", text)
        text = text.replace("`/deslop` from `cursor-team-kit`", "a focused diff review")
        text = text.replace("the `deslop` skill from the `cursor-team-kit` plugin (`/deslop`)", "a focused diff review")
        text = text.replace("from `cursor-team-kit`", "if available")
        text = text.replace("the control skill", "the available project driver")
        text = text.replace("matching control skill", "matching project driver")
        text = text.replace("Cursor cloud agent", "authorized worker in an isolated worktree")
        text = text.replace("Cursor's `/loop` command", "a bounded evidence-driven investigation")
        text = text.replace("under `/loop`", "using an available event watcher or foreground wait")
        text = text.replace("`/loop` per component", "Repeat the check per component")
        text = text.replace("the root agent's store (path in the system prompt)", "a scoped program directory agreed with the operator")
        text = text.replace("Assume the VM dies.", "Plan for interruptions.")
        text = text.replace("`AskQuestion`", "the host question tool")
        path.write_text(text)
