from pathlib import Path

from .context import AgentContext


class PromptBuilder:
    def __init__(self, prompts_dir: Path):
        self.prompts_dir = prompts_dir
        self._cache: dict[str, str] = {}

    def build_system(self, mode_file: str, context: AgentContext) -> str:
        base = self._load("base.md")
        mode = self._load(mode_file)
        return self._format(base + "\n\n---\n\n" + mode, context)

    def build_user_message(self, context: AgentContext) -> str:
        parts: list[str] = []

        parts.append("## Your recent thoughts\n")
        if context.recent_history:
            for entry in context.recent_history:
                parts.append(f"\n### Cycle {entry['cycle']}\n\n{entry['content']}\n\n---")
        else:
            parts.append("\n*This is your first thought. There is no prior history.*")

        parts.append("\n\n## Local Summary\n")
        parts.append(context.local_summary if context.local_summary else "*No local summary yet.*")

        parts.append("\n\n## Global Summary\n")
        parts.append(context.global_summary if context.global_summary else "*No global summary yet.*")

        return "\n".join(parts)

    # ── private ───────────────────────────────────────────────────────────────

    def _load(self, filename: str) -> str:
        if filename not in self._cache:
            self._cache[filename] = (self.prompts_dir / filename).read_text(encoding="utf-8")
        return self._cache[filename]

    def _format(self, template: str, context: AgentContext) -> str:
        # Manual replacement avoids errors when the template contains unrelated {braces}.
        replacements = {
            "session_name": context.session_name,
            "session_path": context.session_path,
            "current_cycle": str(context.cycle),
            "history_path": context.history_path,
            "local_summary_path": context.local_summary_path,
            "global_summary_path": context.global_summary_path,
            "local_summary_check_every": str(context.local_summary_check_every),
            "context_window": str(context.context_window),
        }
        result = template
        for key, value in replacements.items():
            result = result.replace("{" + key + "}", value)
        return result
