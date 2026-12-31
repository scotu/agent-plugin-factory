import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import unittest



class WorktreeHistoryTest(unittest.TestCase):
    def test_scoped_host_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            root = base / "project"
            sibling = base / "project-2"
            env = dict(os.environ, CODEX_HOME=str(base / "codex"), PI_CODING_AGENT_DIR=str(base / "pi"),
                       CLAUDE_CONFIG_DIR=str(base / "claude"), HERMES_HOME=str(base / "hermes"))

            def write(path, *records):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("".join(json.dumps(item) + "\n" for item in records))

            def scan(host):
                script = Path("plugins/pstack/shared/worktree-history.py")
                result = subprocess.check_output(["python3", script, host, root, sibling], env=env, text=True)
                return {path: status for _, status, path in (row.split("\t") for row in result.splitlines())}

            write(base / "codex/sessions/2026/01/01/rollout-one.jsonl",
                  {"type": "session_meta", "payload": {"cwd": str(root)}},
                  {"type": "response_item", "payload": {"text": str(sibling)}})
            write(base / "codex/sessions/2026/01/01/rollout-other.jsonl",
                  {"type": "session_meta", "payload": {"cwd": str(base / "other")}},
                  {"type": "turn_context", "payload": {"cwd": str(sibling)}})
            self.assertEqual(scan("agents"), {str(root): "recent", str(sibling): "review"})
            pi_dir = "--" + str(sibling).lstrip("/").replace("/", "-") + "--"
            write(base / "pi/sessions" / pi_dir / "session.jsonl", {"type": "session", "cwd": str(sibling)})
            self.assertEqual(scan("agents"), {str(root): "recent", str(sibling): "recent"})
            slug = str(sibling).replace("/", "-").replace(".", "-")
            write(base / "claude/projects" / slug / "session.jsonl", {"cwd": str(sibling / "src")})
            self.assertEqual(scan("claude-code"), {str(root): "review", str(sibling): "recent"})
            (base / "hermes").mkdir()
            with sqlite3.connect(base / "hermes/state.db") as db:
                db.execute("CREATE TABLE sessions (cwd, last_activity_at, ended_at, started_at, pinned)")
                db.execute("INSERT INTO sessions VALUES (?, NULL, NULL, 1, 1)", (str(root),))
            self.assertEqual(scan("hermes"), {str(root): "pinned", str(sibling): "review"})
