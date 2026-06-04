"""
cli.py — Main entry point. Stdin se error lo ya file directly run karo.
"""

import sys
import os
import subprocess
import click

from .parser import parse_traceback
from .context import get_source_context, format_context_for_llm
from .llm import explain_error
from .formatter import print_analysis, print_no_error, print_error_msg
from .config import save_config, get_config


@click.group(invoke_without_command=True)
@click.pass_context
@click.option("--file", "-f", "python_file", default=None,
              help="Python file directly run karo")
@click.option("--backend", "-b", default=None,
              type=click.Choice(["ollama", "groq"]),
              help="LLM backend choose karo")
def main(ctx, python_file, backend):
    """
    whyerror — AI-powered Python error explainer

    \b
    Usage examples:
      python app.py 2>&1 | whyerror
      whyerror --file app.py
      whyerror config --backend groq
    """
    if ctx.invoked_subcommand is not None:
        return

    # Backend override
    if backend:
        os.environ["WHYERROR_BACKEND"] = backend

    # Direct file run mode
    if python_file:
        _run_file_mode(python_file)
        return

    # Stdin pipe mode
    if not sys.stdin.isatty():
        _run_stdin_mode()
        return

    # Kuch bhi nahi diya — help dikhao
    click.echo(ctx.get_help())


@main.command()
@click.option("--backend", "-b", default=None,
              type=click.Choice(["ollama", "groq"]),
              help="LLM backend set karo")
@click.option("--model", "-m", default=None,
              help="Ollama model name (default: llama3.2)")
@click.option("--show", is_flag=True, help="Current config dikhao")
def config(backend, model, show):
    """whyerror settings configure karo."""
    if show:
        cfg = get_config()
        click.echo("\nCurrent config:")
        for k, v in cfg.items():
            if k == "groq_api_key" and v:
                click.echo(f"  {k}: ***{v[-4:]}")
            else:
                click.echo(f"  {k}: {v}")
        click.echo()
        return

    updates = {}
    if backend:
        updates["backend"] = backend
    if model:
        updates["ollama_model"] = model

    if updates:
        save_config(updates)
        click.echo(f"Config saved: {updates}")
    else:
        click.echo("Nothing to update. Use --show to see current config.")


def _run_stdin_mode():
    """stdin se piped error text padhna aur analyze karna."""
    try:
        stderr_text = sys.stdin.read()
    except KeyboardInterrupt:
        return

    _analyze_and_print(stderr_text)


def _run_file_mode(python_file: str):
    """Python file directly run karo aur stderr capture karo."""
    if not os.path.exists(python_file):
        print_error_msg(f"File not found: {python_file}")
        sys.exit(1)

    click.echo(f"Running: python {python_file}")

    result = subprocess.run(
        [sys.executable, python_file],
        capture_output=True,
        text=True,
    )

    # stdout print karo (normal output)
    if result.stdout:
        sys.stdout.write(result.stdout)

    # Agar koi error hai toh analyze karo
    if result.returncode != 0 and result.stderr:
        _analyze_and_print(result.stderr)
    elif result.returncode == 0:
        click.echo("✓ No errors. Script ran successfully.")
    else:
        click.echo("Script failed but no stderr output captured.")


def _analyze_and_print(stderr_text: str):
    """Core flow: parse → context → llm → print."""
    error_info = parse_traceback(stderr_text)

    if not error_info:
        print_no_error()
        return

    # Source code context nikalo
    source_ctx = None
    if error_info.filename and error_info.line_number:
        source_ctx = get_source_context(error_info.filename, error_info.line_number)

    context_str = format_context_for_llm(source_ctx)

    # LLM se explanation lo
    try:
        from rich.console import Console
        Console().print("[dim]Analyzing...[/dim]", end="\r")
    except ImportError:
        pass

    explanation = explain_error(
        error_type=error_info.error_type,
        error_message=error_info.error_message,
        traceback=error_info.full_traceback,
        source_context=context_str,
    )

    print_analysis(error_info, explanation)


if __name__ == "__main__":
    main()