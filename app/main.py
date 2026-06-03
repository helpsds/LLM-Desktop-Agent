"""Application entry point."""
from __future__ import annotations

import argparse


def main() -> int:
    parser = argparse.ArgumentParser(description="RemoteDesk-Agent")
    parser.add_argument("mode", choices=["cli", "qq"], nargs="?", default="cli")
    ns = parser.parse_args()

    if ns.mode == "qq":
        from adapters.qq import run_qq_bot

        run_qq_bot()
        return 0

    from adapters.cli_chat import main as cli_chat_main

    return cli_chat_main()


if __name__ == "__main__":
    raise SystemExit(main())

