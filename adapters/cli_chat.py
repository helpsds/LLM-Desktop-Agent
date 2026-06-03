"""Interactive local chat transport for RemoteDesk-Agent."""
from __future__ import annotations

from agent.bootstrap import build_service


def main() -> int:
    service = build_service()
    print("RemoteDesk-Agent CLI chat")
    print("输入任务；输入 exit 退出。")

    while True:
        try:
            user_text = input("你：").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0

        if user_text.lower() in {"exit", "quit", "退出"}:
            return 0

        response = service.handle_text(user_text)
        print(f"Agent：{response.message}")


if __name__ == "__main__":
    raise SystemExit(main())

