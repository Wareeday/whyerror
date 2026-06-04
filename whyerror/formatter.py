"""
formatter.py — Terminal mein clean aur colored output print karta hai
Rich library use karta hai, agar nahi hai toh plain text fallback
"""

def print_analysis(error_info, explanation: dict):
    try:
        from rich.console import Console
        from rich.panel import Panel
        from rich.text import Text
        from rich import box
        _rich_output(error_info, explanation)
    except ImportError:
        _plain_output(error_info, explanation)


def _rich_output(error_info, explanation: dict):
    from rich.console import Console
    from rich.panel import Panel
    from rich.text import Text
    from rich import box

    console = Console()
    confidence = explanation["confidence"]

    # Confidence color
    if confidence >= 80:
        conf_color = "green"
    elif confidence >= 50:
        conf_color = "yellow"
    else:
        conf_color = "red"

    console.print()

    # Header — error type aur location
    header = Text()
    header.append("  ERROR  ", style="bold white on red")
    header.append(f"  {error_info.error_type}", style="bold red")
    if error_info.error_message:
        header.append(f": {error_info.error_message}", style="red")
    console.print(header)

    if error_info.filename and error_info.line_number:
        console.print(
            f"  [dim]→[/dim] [cyan]{error_info.filename}[/cyan] [dim]line {error_info.line_number}[/dim]"
        )

    console.print()

    # What happened
    console.print("[bold]What happened[/bold]")
    console.print(f"  {explanation['what_happened']}")
    console.print()

    # Most likely cause
    console.print("[bold]Most likely cause[/bold]")
    console.print(f"  {explanation['most_likely_cause']}")
    console.print()

    # Fix
    console.print("[bold]How to fix[/bold]")
    console.print(f"  {explanation['fix']}")
    console.print()

    # Confidence
    console.print(
        f"  [dim]Confidence:[/dim] [{conf_color}]{confidence}%[/{conf_color}]"
    )
    console.print()


def _plain_output(error_info, explanation: dict):
    """Rich nahi hai toh plain text output."""
    print()
    print(f"ERROR: {error_info.error_type}: {error_info.error_message}")
    if error_info.filename:
        print(f"  File: {error_info.filename}, line {error_info.line_number}")
    print()
    print("What happened:")
    print(f"  {explanation['what_happened']}")
    print()
    print("Most likely cause:")
    print(f"  {explanation['most_likely_cause']}")
    print()
    print("How to fix:")
    print(f"  {explanation['fix']}")
    print()
    print(f"Confidence: {explanation['confidence']}%")
    print()


def print_no_error():
    try:
        from rich.console import Console
        Console().print("[dim]No Python traceback detected in input.[/dim]")
    except ImportError:
        print("No Python traceback detected in input.")


def print_error_msg(msg: str):
    try:
        from rich.console import Console
        Console().print(f"[red]whyerror:[/red] {msg}")
    except ImportError:
        print(f"whyerror: {msg}")