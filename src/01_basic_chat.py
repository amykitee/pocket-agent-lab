from __future__ import annotations

import argparse

from config import create_client, get_model_name


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Smallest possible OpenAI Responses API example.",
    )
    parser.add_argument(
        "prompt",
        nargs="?",
        default="请用中文解释什么是 AI Agent，并举一个真实场景。",
        help="The prompt to send to the model.",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    client = create_client()
    model = get_model_name()

    response = client.responses.create(
        model=model,
        instructions=(
            "You are a patient teacher for beginners learning agent development. "
            "Prefer concise Chinese explanations."
        ),
        input=args.prompt,
    )

    print(f"Model: {model}")
    print()
    print(response.output_text)


if __name__ == "__main__":
    main()
