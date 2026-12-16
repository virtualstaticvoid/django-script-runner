"""Prints what the script can see, as JSON."""

import json
import sys

if __name__ == "__django_script__":
    print(
        json.dumps(
            {
                "argv": sys.argv,
                "script_args": __script_args__,  # noqa: F821
                "file": __file__,
                "path": sys.path[0],
            }
        )
    )
