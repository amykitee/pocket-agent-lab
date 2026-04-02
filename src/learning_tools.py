from __future__ import annotations

import json
from typing import Callable


RESOURCE_LIBRARY = {
    "responses api": {
        "core_goal": "Learn how to send input and read output_text from a response.",
        "practice": [
            "Write one one-shot prompt.",
            "Add instructions to control response style.",
            "Print the raw response object and inspect it.",
        ],
    },
    "function calling": {
        "core_goal": "Learn how the model asks for tools and how your code returns tool results.",
        "practice": [
            "Define one strict tool schema.",
            "Parse tool_call.arguments with json.loads.",
            "Append function_call_output back into the next request.",
        ],
    },
    "prompt engineering": {
        "core_goal": "Make model behavior more consistent with better system instructions and user prompts.",
        "practice": [
            "Rewrite one vague prompt into a specific task prompt.",
            "Compare a short prompt and a structured prompt.",
            "Record what changed in the output quality.",
        ],
    },
    "rag": {
        "core_goal": "Retrieve external knowledge before the model answers.",
        "practice": [
            "Chunk a small text file.",
            "Retrieve the best matching chunk for a question.",
            "Ask the model to answer using the retrieved text.",
        ],
    },
}


def get_topic_resources(topic: str, level: str) -> str:
    key = topic.strip().lower()
    resource = RESOURCE_LIBRARY.get(key)
    if resource is None:
        resource = {
            "core_goal": f"Build a small learning loop around {topic}.",
            "practice": [
                f"Explain {topic} in your own words.",
                f"Create one Python demo related to {topic}.",
                f"Write down three mistakes you made while learning {topic}.",
            ],
        }

    payload = {
        "topic": topic,
        "level": level,
        "summary": resource["core_goal"],
        "practice_tasks": resource["practice"],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def make_practice_plan(topic: str, days: int, daily_minutes: int) -> str:
    days = max(1, min(days, 14))
    daily_minutes = max(15, min(daily_minutes, 240))

    plan = []
    for day in range(1, days + 1):
        plan.append(
            {
                "day": day,
                "focus": f"{topic} practice block {day}",
                "minutes": daily_minutes,
                "task": (
                    "15 minutes reading docs, 15 minutes coding, "
                    "10 minutes notes, remainder for debugging and reflection."
                ),
            }
        )

    payload = {
        "topic": topic,
        "days": days,
        "daily_minutes": daily_minutes,
        "plan": plan,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


TOOL_SCHEMAS = [
    {
        "type": "function",
        "name": "get_topic_resources",
        "description": "Look up a beginner study summary and practice tasks for a learning topic.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "topic": {
                    "type": "string",
                    "description": "The learning topic, such as Responses API or function calling.",
                },
                "level": {
                    "type": "string",
                    "description": "The learner level, such as beginner or intermediate.",
                },
            },
            "required": ["topic", "level"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "make_practice_plan",
        "description": "Build a short study plan for a topic using a number of days and minutes per day.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "topic": {
                    "type": "string",
                    "description": "The topic to practice.",
                },
                "days": {
                    "type": "integer",
                    "description": "The number of study days to plan.",
                },
                "daily_minutes": {
                    "type": "integer",
                    "description": "How many minutes are available each day.",
                },
            },
            "required": ["topic", "days", "daily_minutes"],
            "additionalProperties": False,
        },
    },
]


TOOL_HANDLERS: dict[str, Callable[..., str]] = {
    "get_topic_resources": get_topic_resources,
    "make_practice_plan": make_practice_plan,
}


def call_tool(name: str, arguments: dict[str, object]) -> str:
    handler = TOOL_HANDLERS.get(name)
    if handler is None:
        raise ValueError(f"Unknown tool: {name}")
    return handler(**arguments)
