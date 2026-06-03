# RemoteDesk-Agent

RemoteDesk-Agent is a local desktop agent inspired by the QQBot project, rebuilt
around explicit safety, approvals, audit logs, and transport separation.

The useful idea is the same: send natural-language tasks from a remote channel
and let the local machine execute them. The important difference is that tools
cannot run directly just because the model asked for them.

## What Works Now

- CLI chat transport
- QQ private-message transport skeleton
- LLM planner through an OpenAI-compatible API
- Offline rule planner when no API key is configured
- Risk-based tool approvals
- Structured audit log with temp-directory fallback
- Unit tests for planner, approval flow, registry, tools, and runner

## Built-In Tools

Read-only tools:

- `get_working_directory`
- `list_directory`
- `read_text_file`
- `find_file`
- `read_clipboard`

Confirmation-required tools:

- `write_clipboard` (`medium`)
- `open_website` (`medium`)
- `request_screenshot` (`medium`)
- `write_text_file` (`high`)
- `open_local_path` (`high`)

## Project Layout

```text
agent/       planner, service, runner, approvals, audit, config
security/    risk policy and approval request models
tools/       tool contracts, registry, desktop/file/web/clipboard tools
adapters/    CLI chat, single-shot CLI, QQ transport
app/         top-level application entry point
tests/       unit tests
qqbot/       reference copy of the original QQBot project
```

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -B -m unittest discover -s tests -v
```

Run interactive CLI chat:

```powershell
python -m app.main cli
```

Example:

```text
you: current directory
Agent: Current working directory collected.

you: take a screenshot
Agent: Confirmation required: request_screenshot, risk=medium.
Reply "confirm" to continue or "cancel" to abort.

you: cancel
Agent: Cancelled the pending operation.
```

Run one tool directly:

```powershell
python -m adapters.cli get_working_directory
python -m adapters.cli read_text_file --set path=README.md --set max_chars=120
python -m adapters.cli request_screenshot
```

`request_screenshot` should return `approval_required` unless you pass
`--confirm`.

## QQ Transport

Set these values in `.env`:

```text
QQ_APP_ID=
QQ_APP_SECRET=
```

Then run:

```powershell
python -m app.main qq
```

The QQ adapter is deliberately thin. It only receives and sends messages. The
shared agent core handles planning, approvals, execution, and auditing.

## LLM Planner

If `.env` contains `OPENAI_API_KEY`, the planner uses the configured
OpenAI-compatible endpoint and the registered tool schemas:

```text
OPENAI_BASE_URL=https://api.deepseek.com/v1
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=deepseek-chat
```

Without an API key, RemoteDesk-Agent uses a deterministic local planner so the
safety and approval flow remains testable offline.

## Safety Model

Every tool declares a risk level. The runner evaluates that risk before running
the tool:

- `read_only` and `low`: run immediately
- `medium`: require confirmation
- `high`: require explicit confirmation
- `critical`: blocked by default

This keeps remote desktop automation useful without allowing direct
model-to-computer execution.

