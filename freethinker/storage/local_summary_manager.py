from pathlib import Path


class LocalSummaryManager:
    def __init__(self, path: Path):
        self.path = path

    def create_new(self, cycle: int, content: str) -> None:
        idx = len(list(self.path.glob("local_summary_*.md"))) + 1
        header = f"# Local Summary — Created at Cycle {cycle}\n\n"
        (self.path / f"local_summary_{idx:03d}.md").write_text(
            header + content, encoding="utf-8"
        )

    def get_latest(self) -> str:
        files = sorted(self.path.glob("local_summary_*.md"))
        return files[-1].read_text(encoding="utf-8") if files else ""
