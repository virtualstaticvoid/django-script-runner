from django.contrib.auth.models import Group

if __name__ == "__django_script__":
    Group.objects.create(name="created by script")
