import argparse
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a PowerPoint (.pptx) from a topic.")
    parser.add_argument("topic", help="Presentation topic (e.g., 'HTML jadvallari')")
    parser.add_argument(
        "--out",
        default="taqdimot.pptx",
        help="Output .pptx path (default: taqdimot.pptx)",
    )
    parser.add_argument("--slides", type=int, default=7, help="Number of slides (3-15, default: 7)")
    parser.add_argument("--lang", default="uz", help="Language hint (default: uz)")
    parser.add_argument("--open", action="store_true", help="Open after creation")
    args = parser.parse_args()

    out = Path(args.out).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)

    from actions.office_tools import office_tools

    result = office_tools(
        {
            "action": "powerpoint",
            "topic": args.topic,
            "file_path": str(out),
            "num_slides": args.slides,
            "language": args.lang,
            "open_after": bool(args.open),
        }
    )
    print(result)


if __name__ == "__main__":
    main()

