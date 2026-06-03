"""Small local CLI transport for development and tests."""
from __future__ import annotations

import argparse
import json

from agent.bootstrap import build_agent
from agent.runner import ToolCall


def _json_default(obj):
    if hasattr(obj, "__dict__"):
        return obj.__dict__
    return str(obj)


def _parse_set_values(items: list[str] | None) -> dict:
    values = {}
    for item in items or []:
        if "=" not in item:
            raise ValueError(f"Expected key=value, got: {item}")
        key, value = item.split("=", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            raise ValueError(f"Empty key in: {item}")
        try:
            values[key] = json.loads(value)
        except json.JSONDecodeError:
            values[key] = value
    return values


def main() -> int:
    parser = argparse.ArgumentParser(description="RemoteDesk-Agent local CLI")
    parser.add_argument("tool", help="Tool name to execute")
    parser.add_argument("--args", default="{}", help="JSON object with tool arguments")
    parser.add_argument("--set", action="append", help="Set one argument as key=value. Can be repeated.")
    parser.add_argument("--confirm", action="store_true", help="Confirm medium/high-risk operation")
    ns = parser.parse_args()

    try:
        arguments = json.loads(ns.args)
    except json.JSONDecodeError as exc:
        print(f"Invalid --args JSON: {exc}")
        return 2
    if not isinstance(arguments, dict):
        print("--args must be a JSON object.")
        return 2
    try:
        arguments.update(_parse_set_values(ns.set))
    except ValueError as exc:
        print(str(exc))
        return 2
    agent = build_agent()
    response = agent.execute_tool(ToolCall(name=ns.tool, arguments=arguments, confirmed=ns.confirm))
    print(json.dumps(response, default=_json_default, ensure_ascii=False, indent=2))
    return 0 if response.status in {"success", "approval_required"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
