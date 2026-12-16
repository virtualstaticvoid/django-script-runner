import argparse
import os
import sys
import traceback
from typing import List

from django.core.management.base import BaseCommand, CommandError

ENTRYPOINT = "__django_script__"


def _validate_file_exists(path):
    abs_path = os.path.abspath(path)
    if not os.path.isfile(abs_path):
        raise argparse.ArgumentTypeError(
            f"The file '{path}' does not exist or is not a valid file."
        )
    return abs_path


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

    def handle(self, *args, script: str, script_args: List[str], **options):
        try:
            with open(script, "r") as f:
                code = f.read()

            # rudimentary entrypoint check
            if ENTRYPOINT not in code:
                self.stderr.write(
                    self.style.ERROR(
                        f"The '{script}' script doesn't provide the '{ENTRYPOINT}' entrypoint."
                    )
                )
                sys.exit(1)

            # https://docs.python.org/3.12/library/functions.html#compile
            compiled = compile(code, script, "exec")

            exec_globals = {
                "__file__": script,
                "__name__": ENTRYPOINT,
                "__script_args__": script_args,
            }

            # https://docs.python.org/3.12/library/functions.html#exec
            exec(compiled, exec_globals)

        except SyntaxError as e:
            raise CommandError(
                f"Syntax error in '{script}' at line {e.lineno}: {e.msg}"
            )

        except Exception as e:
            tb = traceback.format_exc()
            raise CommandError(f"Error while executing '{script}': {e}\n{tb}")

        self.stdout.write(
            self.style.SUCCESS(f"Executed '{script}' script successfully.")
        )
