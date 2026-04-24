import signal

from langchain_core.language_models import BaseChatModel

from .context import AgentContext
from .modes.global_summary_mode import GlobalSummaryMode
from .modes.local_summary_decision_mode import LocalSummaryDecisionMode
from .modes.local_summary_generate_mode import LocalSummaryGenerateMode
from .modes.think_mode import ThinkMode
from .prompt_builder import PromptBuilder
from ..display.console import Console
from ..sender.base_sender import BaseSender
from ..storage.global_summary_manager import GlobalSummaryManager
from ..storage.history_manager import HistoryManager
from ..storage.local_summary_manager import LocalSummaryManager
from ..storage.session_manager import SessionManager


class Orchestrator:
    def __init__(
        self,
        config: dict,
        session_manager: SessionManager,
        history_manager: HistoryManager,
        local_summary_manager: LocalSummaryManager,
        global_summary_manager: GlobalSummaryManager,
        model: BaseChatModel,
        prompt_builder: PromptBuilder,
        console: Console,
        sender: BaseSender,
    ):
        self._cfg = config["agent"]
        self._session = session_manager
        self._history = history_manager
        self._local_summary = local_summary_manager
        self._global_summary = global_summary_manager
        self._console = console
        self._sender = sender
        self._stop = False

        self._think = ThinkMode(model, prompt_builder)
        self._decide = LocalSummaryDecisionMode(model, prompt_builder)
        self._summarise_local = LocalSummaryGenerateMode(model, prompt_builder)
        self._summarise_global = GlobalSummaryMode(model, prompt_builder)

    def run(self) -> None:
        signal.signal(signal.SIGINT, self._handle_interrupt)

        self._console.show_session_info(
            self._session.name,
            str(self._session.path),
        )

        max_cycles = self._cfg["max_cycles"]
        cycle = self._session.current_cycle
        self._console.show_meta(f"Starting at cycle {cycle} / max {max_cycles}")

        delay = self._cfg.get("cycle_delay_seconds", 0)

        while cycle <= max_cycles and not self._stop:
            try:
                self._run_cycle(cycle)
                self._session.advance_cycle()
                cycle += 1
                if delay > 0 and cycle <= max_cycles and not self._stop:
                    self._console.show_waiting(delay, next_cycle=cycle)
            except KeyboardInterrupt:
                break
            except Exception as exc:
                self._console.show_error(f"Cycle {cycle} failed: {exc}")
                raise

        self._console.show_meta(f"Session ended at cycle {cycle - 1}.")

    # ── cycle ─────────────────────────────────────────────────────────────────

    def _run_cycle(self, cycle: int) -> None:
        self._console.show_separator(cycle)
        ctx = self._build_context(cycle)

        # Mode 1 — Think
        self._console.show_meta(f"Cycle {cycle} — Mode 1: Think")
        thought = self._think.execute(ctx)
        self._history.append(cycle, thought)
        self._console.show_output(thought, mode="Mode 1 — Thought")
        self._sender.send(thought)

        # Mode 2 — Local Summary (every N cycles, agent decides)
        if cycle % self._cfg["local_summary_check_every"] == 0:
            self._console.show_meta(f"Cycle {cycle} — Mode 2: Local Summary decision")
            wants_summary = self._decide.execute(ctx, latest_thought=thought)
            if wants_summary:
                self._console.show_meta(f"Cycle {cycle} — Mode 2: Generating new Local Summary")
                new_local = self._summarise_local.execute(ctx, latest_thought=thought)
                self._local_summary.create_new(cycle, new_local)
                self._console.show_output(new_local, mode="Mode 2 — Local Summary")
            else:
                self._console.show_meta(f"Cycle {cycle} — Mode 2: Agent chose to skip Local Summary update")

        # Mode 3 — Global Summary (every N cycles, always runs)
        if cycle % self._cfg["global_summary_every"] == 0:
            self._console.show_meta(f"Cycle {cycle} — Mode 3: Updating Global Summary")
            new_global = self._summarise_global.execute(ctx, latest_thought=thought)
            self._global_summary.update(cycle, new_global)
            self._console.show_output(new_global, mode="Mode 3 — Global Summary")

    def _build_context(self, cycle: int) -> AgentContext:
        return AgentContext(
            cycle=cycle,
            session_name=self._session.name,
            session_path=str(self._session.path),
            history_path=str(self._session.history_path),
            local_summary_path=str(self._session.local_summary_path),
            global_summary_path=str(self._session.global_summary_path),
            recent_history=self._history.get_recent(self._cfg["context_window"]),
            local_summary=self._local_summary.get_latest(),
            global_summary=self._global_summary.get(),
            local_summary_check_every=self._cfg["local_summary_check_every"],
            context_window=self._cfg["context_window"],
        )

    def _handle_interrupt(self, *_) -> None:
        self._console.show_meta("Interrupt received — finishing current cycle then stopping...")
        self._stop = True
