"""QQ private-message transport."""
from __future__ import annotations

import os
import asyncio

from agent.bootstrap import build_service
from agent.config import load_config
from agent.runtime_context import runtime_context


def run_qq_bot() -> None:
    try:
        import botpy
        from botpy.message import C2CMessage
    except Exception as exc:
        raise RuntimeError("qq-botpy is not installed. Run pip install -r requirements.txt") from exc

    load_config()
    app_id = os.getenv("QQ_APP_ID", "").strip()
    app_secret = os.getenv("QQ_APP_SECRET", "").strip()
    if not app_id or not app_secret:
        raise RuntimeError(
            "QQ_APP_ID and QQ_APP_SECRET are required. "
            "Put them in D:\\RemoteDesk-Agent\\.env or set them as environment variables."
        )

    service = build_service()

    class RemoteDeskQQBot(botpy.Client):
        async def on_ready(self):
            print(f"RemoteDesk-Agent QQ bot ready: {self.robot.name}")

        async def on_c2c_message_create(self, message: C2CMessage):
            user_text = (message.content or "").strip()
            if not user_text:
                return
            runtime_context.qq_api = self.api
            runtime_context.qq_user_openid = message.author.user_openid
            runtime_context.event_loop = asyncio.get_running_loop()
            response = service.handle_text(user_text)
            await self.api.post_c2c_message(
                openid=message.author.user_openid,
                msg_type=0,
                msg_seq=message.msg_seq,
                content=response.message,
            )

    bot = RemoteDeskQQBot(intents=botpy.Intents.all())
    bot.run(appid=app_id, secret=app_secret)


if __name__ == "__main__":
    run_qq_bot()
