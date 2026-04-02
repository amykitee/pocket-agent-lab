from __future__ import annotations

from pathlib import Path
import runpy


def main() -> None:
    script = Path(__file__).resolve().parent / "src" / "01_basic_chat.py"
    runpy.run_path(str(script), run_name="__main__")


if __name__ == "__main__":
    main()
