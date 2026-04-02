from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from config import create_client, get_model_name
from learning_tools import TOOL_SCHEMAS, call_tool


SYSTEM_INSTRUCTIONS = """
You are a beginner-friendly study coach for learning AI agents.
Always answer in Chinese.
Explain what you are doing in a way that helps a new developer learn.
When tools provide concrete resources or plans, use them before writing the final answer.
Keep the final answer practical, encouraging, and easy to execute.
""".strip()


@dataclass(slots=True)
class ToolEvent:
    name: str
    arguments: dict[str, Any]
    output: str
    status: str = "success"


@dataclass(slots=True)
class AgentTurnResult:
    reply: str
    tool_events: list[ToolEvent]
    rounds: int


class StudyCoachAgent:
    def __init__(
        self,
        *,
        model: str | None = None,
        system_instructions: str = SYSTEM_INSTRUCTIONS,
        max_rounds: int = 5,
    ) -> None:
        self.client = create_client()
        self.model = model or get_model_name()
        self.system_instructions = system_instructions
        self.max_rounds = max_rounds

    def run_turn(
        self,
        user_message: str,
        history: list[dict[str, str]] | None = None,
    ) -> AgentTurnResult:
        input_items: list[Any] = [
            {
                "role": item["role"],
                "content": item["content"],
            }
            for item in (history or [])
            if item.get("role") and item.get("content")
        ]
        input_items.append({"role": "user", "content": user_message})

        tool_events: list[ToolEvent] = []

        for round_number in range(1, self.max_rounds + 1):
            response = self.client.responses.create(
                model=self.model,
                instructions=self.system_instructions,
                tools=TOOL_SCHEMAS,
                tool_choice="auto",
                input=input_items,
            )

            input_items += list(response.output)
            tool_calls = [
                item for item in response.output if getattr(item, "type", "") == "function_call"
            ]

            if not tool_calls:
                reply = response.output_text.strip()
                if not reply:
                    reply = "这次没有生成可见文本，你可以再问得更具体一点。"
                return AgentTurnResult(reply=reply, tool_events=tool_events, rounds=round_number)

            for tool_call in tool_calls:
                arguments = json.loads(tool_call.arguments) if tool_call.arguments else {}
                try:
                    result = call_tool(tool_call.name, arguments)
                    tool_events.append(
                        ToolEvent(
                            name=tool_call.name,
                            arguments=arguments,
                            output=result,
                            status="success",
                        )
                    )
                except Exception as exc:  # noqa: BLE001
                    result = json.dumps(
                        {
                            "error": str(exc),
                            "tool": tool_call.name,
                        },
                        ensure_ascii=False,
                        indent=2,
                    )
                    tool_events.append(
                        ToolEvent(
                            name=tool_call.name,
                            arguments=arguments,
                            output=result,
                            status="error",
                        )
                    )

                input_items.append(
                    {
                        "type": "function_call_output",
                        "call_id": tool_call.call_id,
                        "output": result,
                    }
                )

        raise RuntimeError(f"Tool loop exceeded the safety limit of {self.max_rounds} rounds.")


def format_tool_events(events: list[ToolEvent]) -> str:
    if not events:
        return "本轮没有触发工具调用。"

    chunks: list[str] = []
    for index, event in enumerate(events, start=1):
        chunks.extend(
            [
                f"[工具 {index}] {event.name} ({event.status})",
                "参数:",
                json.dumps(event.arguments, ensure_ascii=False, indent=2),
                "输出:",
                event.output,
                "",
            ]
        )
    return "\n".join(chunks).rstrip()
