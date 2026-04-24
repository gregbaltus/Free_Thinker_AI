import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

import requests

from .base_sender import BaseSender


class HttpMessageSender(BaseSender):
    def __init__(
        self,
        url: str,
        secret: str,
        session_id: int,
        queue_path: Path,
        timeout: int = 5,
        retry_delays: Optional[List[int]] = None,
    ):
        self._url = url.rstrip("/") + "/api/messages"
        self._headers = {
            "Content-Type": "application/json",
            "x-ingest-secret": secret,
        }
        self._session_id = session_id
        self._queue_path = queue_path
        self._timeout = timeout
        self._retry_delays = retry_delays if retry_delays is not None else [10, 30, 60]

    def send(self, text: str) -> None:
        """Send a thought, retrying inline. On full failure, persist to queue."""
        self.flush_queue()
        if not self._send_with_retries(text):
            self._enqueue(text)

    def flush_queue(self) -> None:
        """Try to send all previously queued messages. Successfully sent entries are removed."""
        if not self._queue_path.exists():
            return

        pending = self._load_queue()
        if not pending:
            return

        remaining = []
        for entry in pending:
            if self._send_with_retries(entry["text"]):
                print(f"  [sender] Flushed queued message from {entry['queued_at']}")
            else:
                remaining.append(entry)

        self._write_queue(remaining)

    # ── private ───────────────────────────────────────────────────────────────

    def _send_with_retries(self, text: str) -> bool:
        """Try once, then retry after each delay in retry_delays. Returns True on success."""
        for attempt, delay in enumerate([0] + self._retry_delays):
            if delay > 0:
                time.sleep(delay)
            try:
                resp = requests.post(
                    self._url,
                    json={"session_id": self._session_id, "text": text},
                    headers=self._headers,
                    timeout=self._timeout,
                )
                resp.raise_for_status()
                if attempt > 0:
                    print(f"  [sender] Sent after {attempt} retries.")
                return True
            except requests.RequestException as exc:
                print(f"  [sender] Attempt {attempt + 1} failed: {exc}")

        print(f"  [sender] All retries exhausted — queuing message.")
        return False

    def _enqueue(self, text: str) -> None:
        entry = {
            "session_id": self._session_id,
            "text": text,
            "queued_at": datetime.now(timezone.utc).isoformat(),
        }
        with open(self._queue_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")

    def _load_queue(self) -> list:
        entries = []
        with open(self._queue_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    entries.append(json.loads(line))
        return entries

    def _write_queue(self, entries: list) -> None:
        if entries:
            with open(self._queue_path, "w", encoding="utf-8") as f:
                for entry in entries:
                    f.write(json.dumps(entry) + "\n")
        else:
            self._queue_path.unlink(missing_ok=True)
