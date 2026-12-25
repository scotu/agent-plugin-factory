#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
# The end-to-end fixtures make their own repositories, even inside a hook.
unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE GIT_COMMON_DIR GIT_PREFIX
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 GIT_ALLOW_PROTOCOL=file
unset GIT_AUTHOR_NAME GIT_AUTHOR_EMAIL GIT_COMMITTER_NAME GIT_COMMITTER_EMAIL
if [ "${1:-}" = --fast ]; then
    exec python3 -B -m unittest tests.test_port_pstack_claude_code tests.test_port_pstack_hermes
fi
exec python3 -B -m unittest discover -s tests
