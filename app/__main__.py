"""CLI 入口。"""
import argparse
from app.pipeline import run_collection


def main():
    parser = argparse.ArgumentParser(description="Content Factory CLI")
    parser.add_argument("command", choices=["collect"], help="命令")
    parser.add_argument("--feed-id", help="指定 feed ID")
    args = parser.parse_args()

    if args.command == "collect":
        result = run_collection(feed_id=args.feed_id)
        print(f"Run {result['run_id']}: {result['status']} ({result['entries_count']} entries, {result['errors_count']} errors)")


if __name__ == "__main__":
    main()
