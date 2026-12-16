#
# execute using the Django `execscript` management command
#
# > python manage.py execscript examples/example.py --app auth
#

import argparse

from django.apps import apps


def example():
    parser = argparse.ArgumentParser(description="Lists the models of the project.")
    parser.add_argument("--app", help="Only list the models of this app.")
    options = parser.parse_args()

    for model in apps.get_models():
        if options.app in (None, model._meta.app_label):
            print(model._meta.label)


# check for entrypoint
if __name__ == "__django_script__":
    example()
