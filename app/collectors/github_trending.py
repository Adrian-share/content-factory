"""GitHub Trending RSS 采集器。

实现方式参考了 https://github.com/huchenme/github-trending-api，
复用其字段习惯（name/url/description/language/stars 等），以便后续扩展。"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

import feedparser
import yaml


def load_feeds(config_path: Path) -> List[Dict[str, Any]]:
    data = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    feeds = data.get("feeds", [])
    return [feed for feed in feeds if feed.get("enabled", True)]


def collect_feed(feed: Dict[str, Any], *, collected_at: str) -> List[Dict[str, Any]]:
    parsed = feedparser.parse(feed["feed_url"])
    if parsed.bozo:
        raise RuntimeError(f"解析 RSS 失败: {feed['id']} -> {parsed.bozo_exception}")

    base_tags = feed.get("tags", [])
    records: List[Dict[str, Any]] = []
    for entry in parsed.entries:
        record = normalize_entry(entry, feed_id=feed["id"], base_tags=base_tags, collected_at=collected_at)
        records.append(record)
    return records


def normalize_entry(
    entry: Any,
    *,
    feed_id: str,
    base_tags: Iterable[str],
    collected_at: str,
) -> Dict[str, Any]:
    entry_guid = getattr(entry, "id", None) or getattr(entry, "guid", None) or getattr(entry, "link", None)
    if not entry_guid:
        fingerprint = f"{getattr(entry, 'title', '')}{getattr(entry, 'link', '')}"
        entry_guid = hashlib.sha256(fingerprint.encode("utf-8")).hexdigest()[:12]

    entry_tags = [tag.term for tag in getattr(entry, "tags", []) if getattr(tag, "term", None)]
    deduped_tags = list(dict.fromkeys(tag for tag in [*base_tags, *entry_tags] if tag))

    record = {
        "id": f"rss:{feed_id}:{entry_guid}",
        "title": getattr(entry, "title", ""),
        "url": getattr(entry, "link", ""),
        "description": getattr(entry, "summary", None),
        "language": extract_language(entry),
        "stars": extract_stars(entry),
        "tags": deduped_tags,
        "source": feed_id,
        "published_at": to_iso(getattr(entry, "published_parsed", None)),
        "collected_at": collected_at,
        "raw_ref": {
            "feed_url": getattr(entry, "href", None) or getattr(entry, "link", None),
            "entry_id": entry_guid,
        },
        "hash": hashlib.sha256((getattr(entry, "title", "") + getattr(entry, "link", "")).encode("utf-8")).hexdigest(),
    }
    return record


def extract_language(entry: Any) -> Optional[str]:
    """尝试从标签或标题推断语言信息。"""
    for tag in getattr(entry, "tags", []) or []:
        term = getattr(tag, "term", "")
        if term.lower() in {"python", "javascript", "go", "rust", "java", "c++", "c#"}:
            return term
    return None


def extract_stars(entry: Any) -> Optional[int]:
    summary = getattr(entry, "summary", "")
    if "star" not in summary.lower():
        return None
    # GitHub Trending RSS 通常包含 "1234 stars" 字样。
    for token in summary.split():
        if token.isdigit():
            return int(token)
    return None


def to_iso(parsed_time: Any) -> Optional[str]:
    if not parsed_time:
        return None
    try:
        timestamp = dt.datetime(*parsed_time[:6], tzinfo=dt.timezone.utc)
        return timestamp.isoformat()
    except Exception:
        return None


def write_records(records: List[Dict[str, Any]], *, output_dir: Path, feed_id: str) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{feed_id}.jsonl"
    with output_path.open("w", encoding="utf-8") as fh:
        for record in records:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    return output_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="GitHub Trending RSS 采集 CLI")
    parser.add_argument("--feeds-config", default="config/feeds.yaml", help="feeds.yaml 路径")
    parser.add_argument("--feed-id", help="仅处理指定 feed id", default=None)
    parser.add_argument("--output-dir", default="data", help="输出目录，默认 data/")
    return parser.parse_args()


def main() -> None:
    from app.database import init_db, get_session, upsert_entry

    args = parse_args()
    init_db()

    feeds = load_feeds(Path(args.feeds_config))
    if args.feed_id:
        feeds = [feed for feed in feeds if feed["id"] == args.feed_id]
        if not feeds:
            raise SystemExit(f"未找到 feed: {args.feed_id}")

    collected_at = dt.datetime.now(dt.timezone.utc).isoformat()
    output_dir = Path(args.output_dir)

    for feed in feeds:
        records = collect_feed(feed, collected_at=collected_at)
        output_path = write_records(records, output_dir=output_dir, feed_id=feed["id"])

        with get_session() as session:
            for record in records:
                upsert_entry(session, record)
            session.commit()

        print(f"✅ {feed['id']} -> {output_path} ({len(records)} 条)")


if __name__ == "__main__":
    main()
