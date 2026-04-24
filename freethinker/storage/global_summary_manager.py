from pathlib import Path


class GlobalSummaryManager:
    def __init__(self, path: Path):
        self.path = path
        self._file = path / "global_summary.md"

    def update(self, cycle: int, content: str) -> None:
        if self._file.exists():
            backup = self.path / f"global_summary_backup_cycle{cycle:03d}.md"
            backup.write_text(self._file.read_text(encoding="utf-8"), encoding="utf-8")

        header = f"# Global Summary — Last updated: Cycle {cycle}\n\n"
        self._file.write_text(header + content, encoding="utf-8")

    def get(self) -> str:
        return self._file.read_text(encoding="utf-8") if self._file.exists() else ""
