from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path


def enforce_retention(file_path: Path, retention_days: int) -> int:
    if not file_path.exists():
        return 0

    cutoff = datetime.now(timezone.utc) - timedelta(days=retention_days)
    kept_lines: list[str] = []
    removed = 0

    for line in file_path.read_text(encoding="utf-8").splitlines():
        if '"generated_at":' not in line:
            kept_lines.append(line)
            continue
        try:
            stamp = line.split('"generated_at":')[1].split('"')[1]
            ts = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        except Exception:
            kept_lines.append(line)
            continue

        if ts >= cutoff:
            kept_lines.append(line)
        else:
            removed += 1

    file_path.write_text("\n".join(kept_lines) + ("\n" if kept_lines else ""), encoding="utf-8")
    return removed
