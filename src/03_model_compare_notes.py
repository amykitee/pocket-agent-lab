from __future__ import annotations

from config import get_model_name


def main() -> None:
    model = get_model_name()
    print("Current model from environment:")
    print(model)
    print()
    print("Tip:")
    print("- Start with gpt-5.4-mini when you want a practical default for learning.")
    print("- Move to a larger model later when your tasks become more complex.")


if __name__ == "__main__":
    main()
