import time

from rich.console import Console as RichConsole
from rich.live import Live
from rich.panel import Panel
from rich.rule import Rule
from rich.text import Text


class Console:
    def __init__(self):
        self._c = RichConsole()

    def show_session_info(self, session_name: str, session_path: str) -> None:
        self._c.print(Panel(
            f"Session: [bold]{session_name}[/bold]\nPath:    {session_path}",
            title="[dim]FreeThinkerAI[/dim]",
            border_style="dim",
        ))

    def show_meta(self, message: str) -> None:
        self._c.print(f"[dim]{message}[/dim]")

    def show_prompt(self, label: str, content: str) -> None:
        self._c.print(Panel(content, title=f"[blue]{label}[/blue]", border_style="blue"))

    def show_output(self, content: str, mode: str) -> None:
        self._c.print(Panel(content, title=f"[green]{mode}[/green]", border_style="green"))

    def show_separator(self, cycle: int) -> None:
        self._c.print(Rule(f"[dim]Cycle {cycle}[/dim]", style="dim"))

    def show_waiting(self, seconds: int, next_cycle: int) -> None:
        with Live(console=self._c, refresh_per_second=2) as live:
            for remaining in range(seconds, 0, -1):
                live.update(Text(
                    f"  Next cycle ({next_cycle}) in {remaining}s...",
                    style="dim",
                ))
                time.sleep(1)

    def show_error(self, message: str) -> None:
        self._c.print(f"[bold red]ERROR:[/bold red] {message}")
