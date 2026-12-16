import json
import os
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from django.contrib.auth.models import Group
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import SimpleTestCase, TestCase

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "tests" / "scripts"


def script(name):
    return str(SCRIPTS / name)


def run(name, *args, **options):
    """Run in process; returns what the script printed and the command's stderr."""
    stdout, stderr = StringIO(), StringIO()
    with redirect_stdout(stdout):
        call_command("execscript", script(name), *args, stderr=stderr, **options)
    return stdout.getvalue(), stderr.getvalue()


def manage(*args):
    """Run as from the command line."""
    return subprocess.run(
        [sys.executable, "-m", "django", "execscript", *args],
        cwd=ROOT,
        env={**os.environ, "DJANGO_SETTINGS_MODULE": "tests.settings"},
        capture_output=True,
        text=True,
    )


class CallCommandTests(SimpleTestCase):
    def test_script_environment(self):
        stdout, _ = run("report.py", "one", "--two")
        self.assertEqual(
            json.loads(stdout),
            {
                "argv": [script("report.py"), "one", "--two"],
                "script_args": ["one", "--two"],
                "file": script("report.py"),
                "path": str(SCRIPTS),
            },
        )

    def test_sibling_import_and_dataclass(self):
        self.assertEqual(run("imports.py")[0], "from sibling\n")

    def test_restores_argv_and_path(self):
        for name, error in [("report.py", None), ("fails.py", ValueError)]:
            with self.subTest(name):
                argv, path = sys.argv[:], sys.path[:]
                if error:
                    with self.assertRaises(error):
                        run(name)
                else:
                    run(name)
                self.assertEqual(sys.argv, argv)
                self.assertEqual(sys.path, path)

    def test_success_message(self):
        stdout, stderr = run("imports.py")
        self.assertNotIn("successfully", stdout)
        self.assertIn("successfully", stderr)

    def test_success_message_is_hidden_when_quiet(self):
        self.assertEqual(run("imports.py", verbosity=0)[1], "")

    def test_exception_propagates(self):
        with self.assertRaisesMessage(ValueError, "script failed"):
            run("fails.py")

    def test_missing_file(self):
        with self.assertRaisesMessage(CommandError, "does not exist"):
            run("missing.py")

    def test_directory(self):
        with self.assertRaisesMessage(CommandError, "not a valid file"):
            run("")

    def test_missing_entrypoint(self):
        with self.assertRaisesMessage(CommandError, "'__django_script__' entrypoint"):
            run("no_entrypoint.py")

    def test_syntax_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "broken.py"
            path.write_text('if __name__ == "__django_script__"\n    pass\n')
            with self.assertRaises(SyntaxError) as cm:
                call_command("execscript", str(path))
        self.assertEqual(cm.exception.filename, str(path))
        self.assertEqual(cm.exception.lineno, 1)


class DatabaseTests(TestCase):
    def test_script_uses_models(self):
        run("models.py")
        self.assertTrue(Group.objects.filter(name="created by script").exists())


class CommandLineTests(SimpleTestCase):
    def test_options_after_the_script_belong_to_the_script(self):
        result = manage("tests/scripts/options.py", "ab", "--count", "2")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "abab\n")

    def test_help_after_the_script_is_the_scripts_help(self):
        result = manage("tests/scripts/options.py", "--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Options script help", result.stdout)

    def test_exit_code(self):
        self.assertEqual(manage("tests/scripts/exits.py", "3").returncode, 3)

    def test_exception_prints_one_traceback(self):
        result = manage("tests/scripts/fails.py")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr.count("Traceback"), 1)
        self.assertIn("ValueError: script failed", result.stderr)

    def test_command_error_return_code(self):
        result = manage("tests/scripts/command_error.py")
        self.assertEqual(result.returncode, 4)
        self.assertEqual(result.stderr, "CommandError: nothing to do\n")
