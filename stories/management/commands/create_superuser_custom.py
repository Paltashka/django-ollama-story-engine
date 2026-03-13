import os
from argparse import ArgumentParser

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "create_superuser_custom [--username] [--email] [--password]; env DJANGO_SUPERUSER_*"

    def add_arguments(self, parser: ArgumentParser) -> None:
        parser.add_argument("--username", default=os.environ.get("DJANGO_SUPERUSER_USERNAME"))
        parser.add_argument("--email", default=os.environ.get("DJANGO_SUPERUSER_EMAIL", ""))
        parser.add_argument("--password", default=os.environ.get("DJANGO_SUPERUSER_PASSWORD"))

    def handle(self, *args: object, **options: object) -> None:
        username = options["username"]
        email = options["email"] or f"{username}@example.com"
        password = options["password"]

        if not username:
            username = input("Username: ")
        if not password:
            from getpass import getpass

            password = getpass("Password: ")
            password2 = getpass("Password (again): ")
            if password != password2:
                self.stderr.write(self.style.ERROR("Passwords do not match."))
                return

        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.WARNING(f'User "{username}" already exists.'))
            return

        User.objects.create_superuser(username=username, email=email, password=password)
        self.stdout.write(self.style.SUCCESS(f'Superuser "{username}" created successfully.'))
