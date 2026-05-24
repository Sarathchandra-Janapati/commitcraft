import subprocess
import sys

import click
import requests
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.text import Text

console = Console()

DEFAULT_MODEL = "llama3.2"
OLLAMA_URL = "http://localhost:11434/api/generate"


def get_staged_diff() -> str:
    """Get the staged git diff."""
    result = subprocess.run(
        ["git", "diff", "--staged"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        console.print("[red]Error:[/red] Not a git repository or git is not installed.")
        sys.exit(1)
    return result.stdout


def get_staged_files() -> list[str]:
    """Get list of staged files."""
    result = subprocess.run(
        ["git", "diff", "--staged", "--name-only"],
        capture_output=True,
        text=True,
    )
    return [f for f in result.stdout.strip().split("\n") if f]


def check_ollama_running() -> bool:
    """Check if Ollama is running locally."""
    try:
        resp = requests.get("http://localhost:11434", timeout=3)
        return resp.status_code == 200
    except requests.exceptions.ConnectionError:
        return False


def list_ollama_models() -> list[str]:
    """List available Ollama models."""
    try:
        resp = requests.get("http://localhost:11434/api/tags", timeout=5)
        data = resp.json()
        return [m["name"] for m in data.get("models", [])]
    except Exception:
        return []


def generate_commit_message(diff: str, model: str) -> str:
    """Send diff to Ollama and get a commit message."""
    prompt = f"""You are an expert software engineer writing git commit messages.
Analyze the following git diff and generate a concise, meaningful commit message.

Follow the Conventional Commits format:
- Start with a type: feat, fix, docs, style, refactor, test, chore
- Add a short summary (max 72 chars) on the first line
- Add a blank line, then bullet points explaining key changes (if needed)
- Be specific and clear - avoid vague messages like "fix bug" or "update code"

Return ONLY the commit message, nothing else. No explanation, no markdown, just the raw commit message.

Git diff:
{diff}"""

    try:
        resp = requests.post(
            OLLAMA_URL,
            json={"model": model, "prompt": prompt, "stream": False},
            timeout=120,
        )
        resp.raise_for_status()
        return resp.json()["response"].strip()
    except requests.exceptions.ConnectionError:
        console.print("[red]Error:[/red] Cannot connect to Ollama. Is it running?")
        console.print("Start it with: [bold]ollama serve[/bold]")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error generating message:[/red] {e}")
        sys.exit(1)


def run_git_commit(message: str) -> bool:
    """Run git commit with the given message."""
    result = subprocess.run(
        ["git", "commit", "-m", message],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        console.print(f"[red]Commit failed:[/red] {result.stderr}")
        return False
    console.print(result.stdout)
    return True


def display_commit_message(message: str, iteration: int = 1) -> None:
    """Display the generated commit message in a nice panel."""
    title = "Suggested Commit Message" + (f" (attempt {iteration})" if iteration > 1 else "")
    console.print()
    console.print(Panel(
        Text(message, style="bold green"),
        title=title,
        border_style="bright_blue",
        padding=(1, 2),
    ))
    console.print()


@click.command()
@click.option("--model", default=DEFAULT_MODEL, show_default=True, help="Ollama model to use")
@click.option("--dry-run", is_flag=True, help="Show message without committing")
@click.option("--list-models", is_flag=True, help="List available Ollama models")
@click.version_option(version="1.0.0", prog_name="commitcraft")
def main(model: str, dry_run: bool, list_models: bool) -> None:
    """
    \b
    commitcraft - AI-powered git commit message generator

    Uses a local Ollama model to analyze your staged changes
    and suggest a meaningful commit message. No API key needed!
    """
    console.print(Panel(
        "[bold bright_blue]commitcraft[/bold bright_blue] - AI-powered commit messages\n"
        "[dim]Powered by Ollama - free & local[/dim]",
        border_style="bright_blue",
        padding=(0, 2),
    ))

    # List models mode
    if list_models:
        models = list_ollama_models()
        if not models:
            console.print("[yellow]No models found or Ollama not running.[/yellow]")
            console.print("Install a model with: [bold]ollama pull llama3.2[/bold]")
        else:
            console.print("[bold]Available models:[/bold]")
            for m in models:
                console.print(f"  - {m}")
        return

    # Check Ollama is running
    if not check_ollama_running():
        console.print(
            "[red]Error:[/red] Ollama is not running.\n\n"
            "Start it with:       [bold]ollama serve[/bold]\n"
            "Install a model with: [bold]ollama pull llama3.2[/bold]\n"
            "Then try again!"
        )
        sys.exit(1)

    console.print(f"[dim]Using model: {model}[/dim]")

    # Get staged diff
    console.print("[dim]Analyzing staged changes...[/dim]")
    diff = get_staged_diff()

    if not diff:
        console.print(
            "[yellow]No staged changes found.[/yellow]\n"
            "Use [bold]git add[/bold] to stage your changes first."
        )
        sys.exit(0)

    # Show staged files
    staged_files = get_staged_files()
    console.print(f"[dim]Found changes in {len(staged_files)} file(s):[/dim]")
    for f in staged_files:
        console.print(f"  [dim]- {f}[/dim]")

    # Truncate diff if too large
    max_diff_chars = 8000
    if len(diff) > max_diff_chars:
        diff = diff[:max_diff_chars] + "\n... (diff truncated)"
        console.print("[yellow]Warning: Large diff detected - truncated for analysis.[/yellow]")

    # Generate message loop
    iteration = 1
    while True:
        with console.status(f"[bold bright_blue]Asking {model} to craft your message...[/bold bright_blue]"):
            message = generate_commit_message(diff, model)

        display_commit_message(message, iteration)

        if dry_run:
            console.print("[dim]Dry run - no commit made.[/dim]")
            break

        console.print("[dim]  y = use this  |  e = edit  |  r = regenerate  |  q = quit[/dim]")
        choice = Prompt.ask(
            "What would you like to do?",
            choices=["y", "e", "r", "q"],
            default="y",
            show_choices=False,
        )

        if choice == "y":
            if run_git_commit(message):
                console.print("\n[bold green]Committed successfully![/bold green]")
            break

        elif choice == "e":
            edited = click.edit(message)
            if edited and edited.strip():
                message = edited.strip()
                console.print("[green]Using your edited message.[/green]")
                if run_git_commit(message):
                    console.print("\n[bold green]Committed successfully![/bold green]")
            else:
                console.print("[yellow]Edit cancelled.[/yellow]")
            break

        elif choice == "r":
            iteration += 1
            console.print("[dim]Regenerating...[/dim]")
            continue

        elif choice == "q":
            console.print("[dim]Aborted. No commit made.[/dim]")
            break
