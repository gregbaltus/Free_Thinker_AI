import re
from pathlib import Path
from typing import Optional

import yaml


class SessionManager:
    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self._name: str = ""
        self._path: Path = Path()
        self._cycle: int = 1
        self._description: str = ""
        self._server_session_id: Optional[int] = None

    # ── public properties ─────────────────────────────────────────────────────

    @property
    def name(self) -> str:
        return self._name

    @property
    def path(self) -> Path:
        return self._path

    @property
    def history_path(self) -> Path:
        return self._path / "history"

    @property
    def local_summary_path(self) -> Path:
        return self._path / "local_summary"

    @property
    def global_summary_path(self) -> Path:
        return self._path / "global_summary"

    @property
    def current_cycle(self) -> int:
        return self._cycle

    @property
    def description(self) -> str:
        return self._description

    @property
    def server_session_id(self) -> Optional[int]:
        return self._server_session_id

    # ── lifecycle ─────────────────────────────────────────────────────────────

    def create_new(self, description: str = "") -> None:
        """Create a new auto-named session (Session1, Session2, ...)."""
        self._init_session(self._next_session_name(), description)

    def create_with_name(self, name: str, description: str = "") -> None:
        """Create a new session with an explicit name."""
        self._init_session(name, description)

    def load(self, name: str) -> None:
        """Resume an existing session by name. Raises if not found."""
        self._name = name
        self._path = self.base_dir / name
        if not self._path.exists():
            raise FileNotFoundError(f"Session '{name}' not found at {self._path}")
        self._init_dirs()
        state = self._load_state()
        self._cycle = state.get("cycle", 1)
        self._description = state.get("description", "")
        self._server_session_id = state.get("server_session_id", None)

    def load_or_create(self, name: str, description: str = "") -> bool:
        """Resume if the session exists, otherwise create it.

        Returns True if a new session was created, False if resumed.
        """
        if (self.base_dir / name).exists():
            self.load(name)
            return False
        self.create_with_name(name, description)
        return True

    def advance_cycle(self) -> None:
        self._cycle += 1
        self._save_state()

    def set_server_session_id(self, server_id: int) -> None:
        self._server_session_id = server_id
        self._save_state()

    # ── private ───────────────────────────────────────────────────────────────

    def _init_session(self, name: str, description: str) -> None:
        self._name = name
        self._path = self.base_dir / name
        self._cycle = 1
        self._description = description
        self._server_session_id = None
        self._init_dirs()
        self._save_state()

    def _init_dirs(self) -> None:
        self._path.mkdir(parents=True, exist_ok=True)
        self.history_path.mkdir(exist_ok=True)
        self.local_summary_path.mkdir(exist_ok=True)
        self.global_summary_path.mkdir(exist_ok=True)

    def _next_session_name(self) -> str:
        nums = [
            int(m.group(1))
            for d in self.base_dir.iterdir()
            if d.is_dir() and (m := re.match(r"^Session(\d+)$", d.name))
        ]
        return f"Session{max(nums) + 1 if nums else 1}"

    def _save_state(self) -> None:
        state: dict = {"cycle": self._cycle, "description": self._description}
        if self._server_session_id is not None:
            state["server_session_id"] = self._server_session_id
        with open(self._path / "state.yaml", "w") as f:
            yaml.dump(state, f)

    def _load_state(self) -> dict:
        state_file = self._path / "state.yaml"
        if not state_file.exists():
            return {"cycle": 1}
        with open(state_file) as f:
            return yaml.safe_load(f) or {"cycle": 1}
