# django-script-runner

Run any Python script in the context of your Django project:

```shell
python manage.py execscript path/to/script.py --any --script arguments
```

One-off data fixes, reports and maintenance jobs often don't deserve a management command of their own. This package
adds a single command to run them as plain scripts, without bringing in a larger toolkit. It has no models, no settings
and no dependencies other than Django.

## Installation

```shell
uv add django-script-runner
```

or, with pip:

```shell
pip install django-script-runner
```

Add the app to your project's settings:

```python
INSTALLED_APPS = [
    # ...
    "django_script_runner",
]
```

## Usage

Write a script, anywhere you like, with a `__django_script__` entrypoint:

```python
# scripts/deactivate_users.py
import argparse

from django.contrib.auth import get_user_model


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--domain", required=True)
    options = parser.parse_args()

    users = get_user_model().objects.filter(email__endswith=f"@{options.domain}")
    print(users.update(is_active=False))


if __name__ == "__django_script__":
    main()
```

Then run it:

```shell
python manage.py execscript scripts/deactivate_users.py --domain example.com
```

There is another script to try in [examples](examples).

### The entrypoint

`__name__` is set to `__django_script__` instead of `__main__`. The command refuses to run a file that doesn't mention
`__django_script__`, which guards against running one that wasn't written for it. It is a simple text check, and not a
security feature.

### Arguments

Everything after the script's path is passed to the script, including options such as `--help`. Use `sys.argv` or
`argparse` as in any other script. The arguments are also available as a list in the `__script_args__` global.

Options for Django itself, such as `--settings` or `-v`, go before the path:

```shell
python manage.py execscript --settings project.settings.local script.py
```

Django looks for `--settings` and `--pythonpath` in the whole command line, so avoid those two names for the options of
your scripts.

### Imports

Scripts can import your project's code as usual, as well as modules from the directory they are in.

### Output and exit codes

Scripts behave as they would with `python script.py`:

| The script | Result |
| --- | --- |
| finishes | exit code 0 |
| calls `sys.exit(n)` | exit code `n` |
| raises `CommandError("...", returncode=n)` | prints the message, exit code `n` |
| raises any other exception | prints the traceback, exit code 1 |

When a script finishes, a success message is written to stderr, so the script's own output can be piped or redirected
safely. Use `-v 0` to hide the message.

### From code

```python
from django.core.management import call_command

call_command("execscript", "scripts/deactivate_users.py", "--domain", "example.com")
```

`sys.argv` and `sys.path` are changed while the script runs and restored afterwards. They are global to the process, so
don't do this in a multi-threaded process such as a web server.

## Security

Scripts run with full access to your project, its settings and its database. Only run scripts you trust, and never build
the path from user input.

## Alternatives

- [django-extensions][django-extensions] has a `runscript` command, which calls the `run()` function of modules found by
  name in `scripts` packages. Choose it if you want that convention, want to run several scripts at once, or already
  use its other commands. The two can be installed together.
- `python manage.py shell < script.py` needs no package, but doesn't pass arguments to the script.
- A [custom management command][mgt-cmd] is the better choice for anything that is a permanent part of your project.

## Supported versions

Django 5.2, 6.0 and 6.1, on Python 3.11 to 3.14 (Django 6.0 and later need Python 3.12 or later).

## License

MIT License. Copyright (c) 2025 Chris Stefano. See [LICENSE](LICENSE) for details.

<!-- links -->

[django-extensions]: https://django-extensions.readthedocs.io/en/latest/runscript.html
[mgt-cmd]: https://docs.djangoproject.com/en/stable/howto/custom-management-commands/
