"""Turn natural language into tool calls."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass

from agent.config import AppConfig
from agent.runner import ToolCall
from tools.registry import ToolRegistry


@dataclass(frozen=True)
class PlannerResult:
    kind: str
    message: str
    tool_call: ToolCall | None = None


class Planner:
    def __init__(self, registry: ToolRegistry, config: AppConfig):
        self.registry = registry
        self.config = config

    def plan(self, user_text: str) -> PlannerResult:
        text = user_text.strip()
        if not text:
            return PlannerResult("message", "Please enter a task.")

        if self.config.openai_api_key:
            llm_result = self._plan_with_llm(text)
            if llm_result is not None:
                return llm_result

        return self._plan_with_rules(text)

    def _plan_with_llm(self, user_text: str) -> PlannerResult | None:
        try:
            from openai import OpenAI
        except Exception:
            return None

        try:
            client = OpenAI(api_key=self.config.openai_api_key, base_url=self.config.openai_base_url)
            response = client.chat.completions.create(
                model=self.config.openai_model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a cautious local desktop agent planner. "
                            "Call exactly one registered tool when it can satisfy the user. "
                            "Never invent tool names. For sending files over QQ, use send_file_to_qq."
                        ),
                    },
                    {"role": "user", "content": user_text},
                ],
                tools=self.registry.schemas(),
                tool_choice="auto",
                temperature=0,
            )
            message = response.choices[0].message
            tool_calls = getattr(message, "tool_calls", None) or []
            if not tool_calls:
                return PlannerResult("message", message.content or "No suitable tool found.")

            first = tool_calls[0]
            arguments = json.loads(first.function.arguments or "{}")
            return PlannerResult(
                "tool_call",
                f"Planning to call {first.function.name}.",
                ToolCall(name=first.function.name, arguments=arguments),
            )
        except Exception as exc:
            return PlannerResult("message", f"LLM planner is unavailable: {exc}")

    def _plan_with_rules(self, user_text: str) -> PlannerResult:
        lower = user_text.lower()

        if self._has_any(lower, ["cwd", "current directory", "working directory"]) or self._has_any(
            user_text, ["当前目录", "工作目录"]
        ):
            return PlannerResult("tool_call", "Reading current working directory.", ToolCall("get_working_directory", {}))

        if self._has_any(lower, ["list directory", "list files", "show files", "dir "]) or self._has_any(
            user_text, ["列出", "查看目录", "文件列表", "有哪些文件"]
        ):
            path = self._extract_named_value(user_text, ["path", "root", "目录", "路径"]) or self._extract_path(user_text)
            return PlannerResult("tool_call", f"Listing directory: {path}", ToolCall("list_directory", {"path": path}))

        if self._has_any(lower, ["send file", "send to qq", "send desktop file"]) or self._has_any(
            user_text, ["发送文件", "发文件", "传文件", "桌面上的文件"]
        ):
            path = self._extract_named_value(user_text, ["path", "file", "路径", "文件"]) or ""
            filename = self._extract_named_value(user_text, ["filename", "name", "文件名", "名字"]) or ""
            root = self._extract_named_value(user_text, ["root", "目录"]) or "desktop"
            if not path and not filename:
                filename = self._last_token(user_text)
            return PlannerResult(
                "tool_call",
                f"Sending file to QQ: {path or filename}",
                ToolCall("send_file_to_qq", {"path": path, "filename": filename, "root": root}),
            )

        if self._has_any(lower, ["read file", "open text", "show file"]) or self._has_any(
            user_text, ["读取文件", "读文件", "查看文件"]
        ):
            path = self._extract_named_value(user_text, ["path", "file", "路径", "文件"]) or self._extract_path(user_text)
            return PlannerResult("tool_call", f"Reading file: {path}", ToolCall("read_text_file", {"path": path}))

        if self._has_any(lower, ["write file", "save file", "create file"]) or self._has_any(
            user_text, ["写文件", "保存文件", "创建文件"]
        ):
            path = self._extract_named_value(user_text, ["path", "file", "路径", "文件"]) or self._extract_path(user_text)
            content = self._extract_content(user_text)
            return PlannerResult(
                "tool_call",
                f"Writing file: {path}",
                ToolCall("write_text_file", {"path": path, "content": content, "overwrite": False}),
            )

        if self._has_any(lower, ["find file", "search file"]) or self._has_any(user_text, ["找文件", "搜索文件"]):
            filename = self._extract_named_value(user_text, ["filename", "file", "文件", "名字"]) or self._last_token(user_text)
            root = self._extract_named_value(user_text, ["root", "目录", "路径"]) or "."
            return PlannerResult("tool_call", f"Searching file: {filename}", ToolCall("find_file", {"filename": filename, "root": root}))

        if self._has_any(lower, ["write clipboard", "copy to clipboard"]) or self._has_any(user_text, ["写剪贴板", "复制到剪贴板"]):
            content = self._extract_content(user_text)
            return PlannerResult("tool_call", "Writing clipboard.", ToolCall("write_clipboard", {"text": content}))

        if self._has_any(lower, ["read clipboard", "clipboard content"]) or self._has_any(user_text, ["读剪贴板", "剪贴板内容"]):
            return PlannerResult("tool_call", "Reading clipboard.", ToolCall("read_clipboard", {}))

        if self._has_any(lower, ["open website", "open url", "browse "]) or self._has_any(user_text, ["打开网页", "打开网站"]):
            url = self._extract_url(user_text)
            return PlannerResult("tool_call", f"Opening website: {url}", ToolCall("open_website", {"url": url}))

        if self._has_any(lower, ["open path", "open local", "open file"]) or self._has_any(user_text, ["打开本地", "打开路径", "打开文件夹"]):
            path = self._extract_named_value(user_text, ["path", "file", "路径", "文件"]) or self._extract_path(user_text)
            return PlannerResult("tool_call", f"Opening local path: {path}", ToolCall("open_local_path", {"path": path}))

        if self._has_any(lower, ["screenshot", "screen capture"]) or self._has_any(user_text, ["截图", "截屏", "屏幕"]):
            return PlannerResult("tool_call", "Requesting screenshot.", ToolCall("request_screenshot", {}))

        return PlannerResult(
            "message",
            (
                "I can list directories, read/write/search files, read/write clipboard, "
                "open websites/local paths, send supported files to QQ, and take screenshots."
            ),
        )

    def _has_any(self, text: str, needles: list[str]) -> bool:
        return any(needle in text for needle in needles)

    def _extract_path(self, user_text: str) -> str:
        quoted = re.search(r"[\"'“”](.+?)[\"'“”]", user_text)
        if quoted:
            return quoted.group(1)
        match = re.search(r"(?:path|file|目录|路径|文件)\s*[:：]?\s*([A-Za-z]:\\[^\s]+|\.{1,2}|[^\s]+)", user_text)
        if match:
            return match.group(1).strip()
        return "."

    def _extract_content(self, user_text: str) -> str:
        match = re.search(r"(?:content|text|内容)\s*[:：]\s*(.+)$", user_text, re.DOTALL)
        if match:
            return match.group(1).strip()
        quoted = re.findall(r"[\"'“”](.+?)[\"'“”]", user_text, flags=re.DOTALL)
        if len(quoted) >= 2:
            return quoted[-1]
        return ""

    def _extract_url(self, user_text: str) -> str:
        match = re.search(r"(https?://[^\s]+|[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?:/[^\s]*)?)", user_text)
        return match.group(1) if match else ""

    def _extract_named_value(self, user_text: str, names: list[str]) -> str | None:
        for name in names:
            match = re.search(rf"{re.escape(name)}\s*[:：]\s*([^\s]+)", user_text, re.IGNORECASE)
            if match:
                return match.group(1)
        return None

    def _last_token(self, user_text: str) -> str:
        parts = user_text.strip().split()
        return parts[-1] if parts else ""

