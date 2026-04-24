import argparse
import os
import re
from pathlib import Path

import yaml
from dotenv import load_dotenv

from freethinker.agent.orchestrator import Orchestrator
from freethinker.agent.prompt_builder import PromptBuilder
from freethinker.display.console import Console
from freethinker.providers.factory import ProviderFactory
from freethinker.storage.global_summary_manager import GlobalSummaryManager
from freethinker.storage.history_manager import HistoryManager
from freethinker.storage.local_summary_manager import LocalSummaryManager
from freethinker.storage.session_manager import SessionManager


def load_config(path: str) -> dict:
    load_dotenv()
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    expanded = re.sub(
        r"\$\{([^}]+)\}",
        lambda m: os.environ.get(m.group(1), m.group(0)),
        raw,
    )
    return yaml.safe_load(expanded)


def main() -> None:
    parser = argparse.ArgumentParser(description="FreeThinkerAI — autonomous thinking agent")
    parser.add_argument(
        "--session", type=str, default=None,
        help="Session name. Creates a new session with that name if it does not exist, "
             "resumes it if it does. Omit to auto-create Session1, Session2, ...",
    )
    parser.add_argument(
        "--description", type=str, default=None,
        help="Short description for a new session (ignored when resuming). "
             "Defaults to 'FreeThinkerAI — <session_name>'.",
    )
    parser.add_argument(
        "--sendServer", action="store_true",
        help="Send each thought to the remote backend server.",
    )
    parser.add_argument(
        "--config", type=str, default="config.yaml",
        help="Path to config file (default: config.yaml).",
    )
    args = parser.parse_args()

    config = load_config(args.config)
    sessions_dir = Path(config.get("sessions_dir", "sessions"))
    prompts_dir = Path(config.get("system_prompts_dir", "system_prompts"))

    session_manager = SessionManager(sessions_dir)

    if args.session:
        is_new = session_manager.load_or_create(args.session)
    else:
        session_manager.create_new()
        is_new = True

    # Apply description only when creating a new session.
    if is_new and args.description:
        session_manager._description = args.description
        session_manager._save_state()

    # Default description computed after session name is known.
    if is_new and not session_manager.description:
        session_manager._description = f"FreeThinkerAI — {session_manager.name}"
        session_manager._save_state()

    model = ProviderFactory.create(config)
    prompt_builder = PromptBuilder(prompts_dir)
    console = Console()

    history_manager = HistoryManager(
        session_manager.history_path,
        cycles_per_file=config["agent"]["history_cycles_per_file"],
    )
    local_summary_manager = LocalSummaryManager(session_manager.local_summary_path)
    global_summary_manager = GlobalSummaryManager(session_manager.global_summary_path)

    # Sender is wired here — NullSender when --sendServer is absent (no changes elsewhere).
    sender = _build_sender(args.sendServer, config, session_manager, console)

    orchestrator = Orchestrator(
        config=config,
        session_manager=session_manager,
        history_manager=history_manager,
        local_summary_manager=local_summary_manager,
        global_summary_manager=global_summary_manager,
        model=model,
        prompt_builder=prompt_builder,
        console=console,
        sender=sender,
    )
    orchestrator.run()


def _build_sender(enabled: bool, config: dict, session_manager: SessionManager, console: Console):
    from freethinker.sender.null_sender import NullSender
    if not enabled:
        return NullSender()

    from freethinker.sender.http_sender import HttpMessageSender

    server_cfg = config.get("server", {})
    is_new = session_manager.server_session_id is None

    if is_new:
        import requests
        url = server_cfg["url"].rstrip("/")
        secret = server_cfg["secret"]
        timeout = server_cfg.get("timeout_seconds", 5)
        try:
            resp = requests.post(
                f"{url}/api/sessions",
                json={"name": session_manager.name, "description": session_manager.description},
                headers={"x-ingest-secret": secret, "Content-Type": "application/json"},
                timeout=timeout,
            )
            resp.raise_for_status()
            server_id = resp.json()["session_id"]
            session_manager.set_server_session_id(server_id)
            console.show_meta(f"Backend session registered (id={server_id})")
        except Exception as exc:
            console.show_error(f"Could not register session on server: {exc}. Continuing without sending.")
            return NullSender()

    queue_path = session_manager.path / "pending_messages.jsonl"
    return HttpMessageSender(
        url=server_cfg["url"],
        secret=server_cfg["secret"],
        session_id=session_manager.server_session_id,
        queue_path=queue_path,
        timeout=server_cfg.get("timeout_seconds", 5),
        retry_delays=server_cfg.get("inline_retry_delays", [10, 30, 60]),
    )


if __name__ == "__main__":
    main()
