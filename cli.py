"""Command-line interface for the IT Asset Management System.

Run it directly with:
    python cli.py
    python -m cli

To populate demo accounts and data run the following command:
    python -m database.seed --reset

This CLI shares the same underlying services and data store as the FastAPI app.
"""

import sys

from terminal.app import main

if __name__ == "__main__":
    sys.exit(main())