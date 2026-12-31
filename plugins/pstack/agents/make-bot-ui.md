---
name: make-bot-ui
description: Build a local control page for a bot with a user-supplied webhook and server-side credentials.
disable-model-invocation: true
---

# Build a bot control page

Use an existing, authorized webhook. Ask for the provider's documented request contract, allowed actions, expected response and a safe test target. If the endpoint is missing, build a local preview with a mock receiver and list the missing setup. Never invent a provider API or ask for secrets in chat.

## Contract and credentials

Agree on each action's label, required fields and expected result. Have the operator configure the HTTPS endpoint and any signing or authentication material through the project's server-side secret store or environment. Follow the provider's documented headers or signature scheme. Keep the URL, secrets and tokens out of the browser, repository, logs and screenshots.

## Page and local server

Use the project's existing stack. Bind to loopback by default. Show only the agreed controls and ask for confirmation before consequential actions. Send a same-origin POST to the local server with the action ID and validated fields. Reject unknown actions, unexpected fields and cross-origin requests. Authenticate the operator and protect state-changing requests against CSRF.

The server maps each action to a fixed allowlisted destination and payload. Never accept an arbitrary URL or headers from the browser. Use a short timeout and refuse redirects. Treat responses as untrusted data. Return only a safe status and request ID. Distinguish an accepted request from a completed bot action. Avoid automatic retries unless the receiver supports idempotency.

## Verify and hand off

Exercise the page against a local stub. Check the exact payload and authorization behavior with dummy credentials, rejected requests, timeout handling and duplicate clicks. Inspect browser traffic and logs for leaks. Send a real test only with authorization for that action. Report what the receiver confirmed and any outstanding setup.

For remote access, use an existing authenticated private network such as Tailscale only with approval. Keep the backend on loopback and use a restricted proxy. Verify access from an authorized peer and rejection from an unauthorized client. Give the operator the URL and shutdown instructions.
