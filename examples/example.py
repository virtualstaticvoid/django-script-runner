#
# execute using the Django `execscript` management command
#
# > python manage.py execscript <script.py>
#

import argparse
import logging
from typing import List, TYPE_CHECKING

logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    __script_args__: List[str] = []


def example():
    logger.info("Running example")
    logger.info(f"CLI arguments: {__script_args__}")

    # TODO: write code to do whatever needs to be done...

    return None


# check for entrypoint
if __name__ == "__django_script__":
    example()
