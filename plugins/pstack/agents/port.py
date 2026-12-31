"""Portable pstack subset. Keep supporting text outside skill discovery."""
import json
import shutil
from pathlib import Path

SKILLS = ("arena", "no-prose", "statechart")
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
    for name in SKILLS:
        dest = out / "skills" / name
        shutil.copytree(src / "skills" / name, dest)
        skill = dest / "SKILL.md"
        text = skill.read_text().replace("disable-model-invocation: true\n", "")
        if name == "statechart":
            text = text.replace("# Statechart", "# Statechart\n\nUse trusted inputs only. Lean elaborates package code and the worker imports the view as executable code.", 1)
        else:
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
        skill.write_text(text)
    playbook = (src / "skills/poteto-mode/playbooks/eval.md").read_text()
    playbook = replace(playbook, "4. **Spawn", "7. **Read", """4. Run each preregistered condition in an isolated directory using the same model and prompt per task. Apply the economy policy. If variance could change the decision, seek approval for repeats and report spread. Treat noisy differences as inconclusive.
5. Grade deterministic checks first. For subjective scores use the economy judging rule. Blind graders to the model and condition. Give them only sanitized outputs and the rubric.
6. Verify actual file reads and contamination from the run-specific evidence described by the adapter. Report leaks, dropouts and missing evidence before any per-protocol analysis. Report all assigned runs.
""")
    (docs / "eval.md").write_text(playbook.replace("Compare to the judge", "If a judge ran, compare to the judge"))
