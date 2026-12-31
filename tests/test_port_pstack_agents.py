import tempfile
import unittest
from pathlib import Path

from factory.build import Context, HookError, load_hook, validate_skills


class AgentsPortTest(unittest.TestCase):
    def test_port_and_references(self):
        here = Path(__file__).resolve().parents[1] / "plugins/pstack/agents"
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src"
            out = Path(tmp) / "out"
            out.mkdir()
            (src / "skills").mkdir(parents=True)
            (src / "LICENSE").write_text("MIT")
            (src / "plugin.json").write_text('{"version":"1"}')
            for name, body in {
                "poteto-mode": "## Autonomy\n## Writing the reply",
                "swarm": "3. Pick the worker\n4. Give each\nSpawn all N\nEvery brief",
                "arena": "3. Pick the runners\n4. Give each\nSpawn all N\nIf a candidate\nAfter all Phase B\n## Phase D",
                "no-prose": "[Eval](../poteto-mode/playbooks/eval.md)\nRun 3 fresh isolated replicates per condition",
                "statechart": "# Statechart",
                "principle-encode-lessons-in-structure": "Structure",
                "principle-laziness-protocol": "Simplicity",
                "principle-prove-it-works": "Proof",
                "principle-redesign-from-first-principles": "Design",
                "principle-separate-before-serializing-shared-state": "Isolation",
            }.items():
                path = src / "skills" / name / "SKILL.md"
                path.parent.mkdir()
                path.write_text(f"---\nname: {name}\ndescription: Example\ndisable-model-invocation: true\n---\n{body}\n")
            play = src / "skills/poteto-mode/playbooks/eval.md"
            play.parent.mkdir(parents=True, exist_ok=True)
            play.write_text("4. **Spawn\n7. **Read")
            (play.parent.parent / "worker.md").write_text("Worker")
            load_hook(here)(src, out, Context("pstack", "agents", here, "sha", "main"))
            validate_skills(out)
            self.assertEqual({p.name for p in (out / "skills").iterdir()}, {p.name for p in (src / "skills").iterdir()})
            self.assertIn("one worker per distinct slice", (out / "skills/swarm/SKILL.md").read_text())
            self.assertIn("allow_implicit_invocation: false", (out / "skills/swarm/agents/openai.yaml").read_text())
            self.assertIn("one isolated trial", (out / "skills/no-prose/SKILL.md").read_text())
            self.assertNotIn("disable-model-invocation", (out / "skills/arena/SKILL.md").read_text())
            (out / "docs/pi.md").unlink()
            with self.assertRaisesRegex(HookError, "broken reference"):
                validate_skills(out)
