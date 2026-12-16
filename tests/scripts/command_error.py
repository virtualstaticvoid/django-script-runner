from django.core.management.base import CommandError

if __name__ == "__django_script__":
    raise CommandError("nothing to do", returncode=4)
