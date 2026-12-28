"""Vercel production build tasks for the Django service."""
import os
import subprocess
import sys


def main():
    # Preview builds must never mutate the production database.
    if os.getenv("VERCEL_ENV") != "production":
        print("Skipping database migrations outside the production deployment.")
        return

    commands = [
        [sys.executable, "manage.py", "migrate", "--noinput"],
        [sys.executable, "manage.py", "create_lab_roles"],
    ]
    for command in commands:
        subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
