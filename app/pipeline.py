"""采集流程编排。"""
import datetime as dt
from pathlib import Path
from app.database import init_db, get_session, upsert_entry
from app.models import Run
from app.collectors.github_trending import load_feeds, collect_feed, write_records


def run_collection(
    config_path: Path = Path("config/feeds.yaml"),
    output_base: Path = Path("data"),
    feed_id: str | None = None,
) -> dict:
    """执行一次完整采集，返回运行结果字典。"""
    init_db()

    now = dt.datetime.now(dt.timezone.utc)
    run_id = f"run_{now.strftime('%Y%m%d_%H%M%S')}"
    date_str = now.strftime("%Y-%m-%d")
    output_dir = output_base / date_str

    feeds = load_feeds(config_path)
    if feed_id:
        feeds = [f for f in feeds if f["id"] == feed_id]

    total_entries = 0
    errors = 0

    with get_session() as session:
        for feed in feeds:
            try:
                records = collect_feed(feed, collected_at=now.isoformat())
                write_records(records, output_dir=output_dir, feed_id=feed["id"])
                for record in records:
                    upsert_entry(session, record)
                total_entries += len(records)
            except Exception as e:
                errors += 1
                print(f"Error collecting {feed['id']}: {e}")

        end_at = dt.datetime.now(dt.timezone.utc).isoformat()
        status = "success" if errors == 0 else ("degraded" if total_entries > 0 else "failed")

        run = Run(
            run_id=run_id,
            date=date_str,
            status=status,
            start_at=now.isoformat(),
            end_at=end_at,
            entries_count=total_entries,
            errors_count=errors,
        )
        session.add(run)
        session.commit()

    return {
        "run_id": run_id,
        "status": status,
        "entries_count": total_entries,
        "errors_count": errors,
    }
