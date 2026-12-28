"""Vercel production build tasks for the Django service."""
import os
import subprocess
import sys


def main():
    # Preview builds must never mutate the production database.
    if os.getenv("VERCEL_ENV") not in {"production", "preview"}:
        print("Skipping database migrations outside a Vercel deployment.")
        return

    commands = [
        [sys.executable, "manage.py", "migrate", "--noinput"],
        [sys.executable, "manage.py", "create_lab_roles"],
    ]
    for command in commands:
        subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
