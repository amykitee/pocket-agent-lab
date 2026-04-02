from __future__ import annotations

import argparse

from agent_runtime import StudyCoachAgent, format_tool_events


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Tool-calling agent demo using the Responses API.",
    )
    parser.add_argument(
        "prompt",
        nargs="?",
        default="我每天能学 90 分钟，帮我做一个 7 天的 function calling 学习计划。",
        help="The user request for the study coach agent.",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    agent = StudyCoachAgent()
    result = agent.run_turn(args.prompt)

    print(f"Model: {agent.model}")
    print()
    print("Assistant:")
    print(result.reply)
    print()
    print("Tool Trace:")
    print(format_tool_events(result.tool_events))


if __name__ == "__main__":
    main()
