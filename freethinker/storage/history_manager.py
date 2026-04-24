import re
from pathlib import Path
from typing import List


class HistoryManager:
    def __init__(self, path: Path, cycles_per_file: int):
        self.path = path
        self.cycles_per_file = cycles_per_file
        self._entries: List[dict] = []
        self._load_all()

    def append(self, cycle: int, content: str) -> None:
        self._entries.append({"cycle": cycle, "content": content})
        self._write_file_for(cycle)

    def get_recent(self, n: int) -> List[dict]:
        return self._entries[-n:] if self._entries else []

    # ── private ───────────────────────────────────────────────────────────────

    def _file_index(self, cycle: int) -> int:
        return ((cycle - 1) // self.cycles_per_file) + 1

    def _write_file_for(self, cycle: int) -> None:
        idx = self._file_index(cycle)
        start = (idx - 1) * self.cycles_per_file + 1
        end = idx * self.cycles_per_file
        entries = [e for e in self._entries if start <= e["cycle"] <= end]

        lines = [f"# History — Cycles {start}–{end}\n"]
        for entry in entries:
            lines.append(f"\n## Cycle {entry['cycle']}\n")
            lines.append(entry["content"])
            lines.append("\n\n---")

        (self.path / f"history_{idx:03d}.md").write_text("\n".join(lines), encoding="utf-8")

    def _load_all(self) -> None:
        for f in sorted(self.path.glob("history_*.md")):
            self._entries.extend(self._parse_file(f))

    def _parse_file(self, path: Path) -> List[dict]:
        content = path.read_text(encoding="utf-8")
        entries = []
        # Split on "## Cycle N" headings
        sections = re.split(r"\n## Cycle (\d+)\n", content)
        for i in range(1, len(sections), 2):
            body = sections[i + 1].strip().rstrip("---").strip()
            entries.append({"cycle": int(sections[i]), "content": body})
        return entries
