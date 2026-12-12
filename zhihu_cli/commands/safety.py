"""Shared CLI controls for sending and confirming remote changes."""

from __future__ import annotations

import sys
from contextlib import redirect_stdout
from functools import wraps

import click
from click.core import ParameterSource


def preview_by_default(function):
    """Reuse a command's offline --dry-run path until explicitly executed."""

    @click.option("--execute", is_flag=True, help="Send now. The default is an offline preview.")
    @wraps(function)
    def guarded(*args, execute, **kwargs):
        if execute and kwargs["dry_run"]:
            raise click.UsageError("Choose either --dry-run or --execute.")
        source = click.get_current_context().get_parameter_source("execute")
        kwargs["dry_run"] = not (execute and source == ParameterSource.COMMANDLINE)
        return function(*args, **kwargs)

    return guarded


def confirm_action(message: str) -> None:
    """Keep prompts and echoed input out of machine-readable stdout."""
    with redirect_stdout(sys.stderr):
        click.confirm(message, abort=True, err=True)
