import argparse
import os
import runpy
import sys
import tokenize
from contextlib import contextmanager

from django.core.management.base import BaseCommand, CommandError

ENTRYPOINT = "__django_script__"


def _validate_file_exists(path):
    abs_path = os.path.abspath(path)
    if not os.path.isfile(abs_path):
        raise argparse.ArgumentTypeError(
            f"The file '{path}' does not exist or is not a valid file."
        )
    return abs_path


def _has_entrypoint(script):
    # rudimentary check; syntax and encoding errors are left for Python to
    # report when the script is executed
    try:
        with tokenize.open(script) as f:
            return ENTRYPOINT in f.read()
    except (SyntaxError, UnicodeDecodeError):
        return True


@contextmanager
def _script_environment(script, script_args):
    """Mimic the `sys.argv` and `sys.path` of running `python script.py`."""
    argv, path = sys.argv, sys.path[:]
    sys.argv = [script, *script_args]
    sys.path.insert(0, os.path.dirname(script))
    try:
        yield
    finally:
        sys.argv = argv
        sys.path[:] = path


class Command(BaseCommand):
    help = "Runs a Python script in the context of the Django application."

    def add_arguments(self, parser):
        parser.add_argument(
            "script",
            type=_validate_file_exists,
            help="Python script to execute.",
        )

        parser.add_argument(
            "script_args",
            nargs=argparse.REMAINDER,
            help="Arguments to pass to the script.",
        )

    def handle(self, *args, script, script_args, verbosity=1, **options):
        if not _has_entrypoint(script):
            raise CommandError(
                f"The '{script}' script doesn't provide the '{ENTRYPOINT}' entrypoint."
            )

        # exceptions, including SystemExit, deliberately propagate so that
        # tracebacks and exit codes are the same as for any other Python script
        with _script_environment(script, script_args):
            runpy.run_path(
                script,
                init_globals={"__script_args__": list(script_args)},
                run_name=ENTRYPOINT,
            )

        # use stderr, so that the output of the script can be piped
        if verbosity > 0:
            self.stderr.write(
                f"Executed '{script}' script successfully.", self.style.SUCCESS
            )
