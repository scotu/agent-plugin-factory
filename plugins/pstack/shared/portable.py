"""Shared changes for features that depend on the host's session store."""
import re
import shutil
from pathlib import Path


def replace(text, start, end, value):
    try:
        first = text.index(start)
        last = text.index(end, first)
    except ValueError as exc:
        raise RuntimeError(f"worktree-audit.sh changed around {start}") from exc
    return text[:first] + value + text[last:]


def adapt_worktrees(out, target):
    scripts = out / "skills/poteto-mode/scripts"
    audit = scripts / "worktree-audit.sh"
    if not audit.exists():
        return
    text = audit.read_text()
    if "# Transcripts dir:" not in text:
        raise RuntimeError("worktree-audit.sh changed its session lookup")
    text = text.replace("most recent chat that", "most recent session that")
    text = text.replace("operated in it.", "recorded it as a workspace.")
    text = text.replace("prs=$(mktemp)", "prs=$(mktemp) || exit 1")
    text = text.replace("awk '/^worktree /{print $2", "awk '/^worktree /{print substr($0,10)")
    text = text.replace("repo=\"", 'scripts=$(cd "$(dirname "$0")" && pwd -P) || exit 1\nrepo="', 1)
    text = replace(text, "# The base drives", "git rev-parse --verify", "# Use local refs only. An audit must not change the repository.\n")
    text = replace(text, "# GNU coreutils", "# PR state", "")
    text = replace(text, "# Transcripts dir:", 'echo "# base:', f'''now=$(date +%s)
history=$(mktemp) || exit 1
trap 'rm -f "$prs" "$history"' EXIT
roots=()
while IFS= read -r wt; do roots+=("$wt"); done < <(git worktree list --porcelain | sed -n 's/^worktree //p')
python3 "$scripts/worktree-history.py" {target} "${{roots[@]}}" > "$history" ||
    echo "warn: session metadata incomplete; verify usage manually" >&2

''')
    text = replace(text, "# Most recent chat", 'printf "%s\\t%s', '''# An absent or old record cannot prove that a worktree is idle.
    last=unknown
    activity=review
    while IFS=$'\\t' read -r day state path; do
        if [ "$path" = "$wt" ]; then
            last=$day
            activity=$state
            break
        fi
    done < "$history"
    case "$dirty:$pr:$activity" in
        wip:*|scratch:*) bucket=hold-wip ;;
        *:*/open:*|*:*/draft:*) bucket=hold-open-pr ;;
        *:pinned) bucket=hold-pinned ;;
        *:recent) bucket=verify-recent-chat ;;
        *) bucket=review ;;
    esac

    ''')
    text = text.replace("git -C \"$wt\" status", "git --no-optional-locks -C \"$wt\" status")
    text = text.replace("status --porcelain 2>/dev/null)", "status --porcelain 2>/dev/null || echo unavailable)")
    text = text.replace("LAST_CHAT", "LAST_SESSION")
    text = text.replace("while read -r wt;", "while IFS= read -r wt;")
    text = text.replace('rm -f "$prs"\n', '')
    audit.write_text(text.rstrip() + "\n")
    shutil.copy2(Path(__file__).with_name("worktree-history.py"), scripts)
    play = out / "skills/poteto-mode/playbooks/worktree-cleanup.md"
    if play.exists():
        text = play.read_text()
        text = replace(text, "1. Snapshot", "**Reply:**", """1. Record disk usage and run `scripts/worktree-audit.sh [-b <base>] [repo-path]` with Python 3 available. It reads local refs, PR status and host session metadata. Check base freshness separately. Use paths from `git worktree list`.
2. Check active and pinned sessions with the operator. The date reflects workspace metadata only. Missing or old history requires review. Preserve uncertain paths and any worktree with local changes, untracked files or ignored artifacts.
3. Confirm each exact removal with the operator. Use ordinary `git worktree remove` on clean, confirmed paths only. Never force removal. Check disk usage again and report blocked paths.
4. Inventory simulator and cache usage separately. Remove only individually approved items.

""")
        play.write_text(text)


def remove_bot_links(out):
    for relative in ("skills/poteto-help/SKILL.md", "UPSTREAM-README.md", "docs/guide/09-make-it-yours.md"):
        path = out / relative
        if not path.exists():
            continue
        text = path.read_text()
        text = re.sub(r"^## Build a bot UI.*?\n(?=\*\*Pitfall:)", "", text, flags=re.M | re.S)
        text = re.sub(r"^\|.*make-bot-ui.*\n", "", text, flags=re.M)
        path.write_text(text)
