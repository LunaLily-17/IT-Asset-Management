"""Terminal version of the IT Asset Management System.

    python cli.py        (or: python -m cli)

Log in with one of the seeded accounts (python -m database.seed --reset).
The menus call the same services as the FastAPI app and use the same data.
"""
import sys

from terminal.app import main

if __name__ == "__main__":
    sys.exit(main())
