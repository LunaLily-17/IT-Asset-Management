# IT Asset Management System

## 1. Project Overview

The **IT Asset Management System** is a Python terminal application for managing IT assets, assigning assets to employees, system administration and auditing.

The application is run from the command line with `python cli.py`. Users log in with a username and password and see a menu based on their role. Employee requests are stored in the JSON database and can be reviewed by the Asset Manager from the Employee requests menu.

The code is split into separate layers (terminal menus, services, models and data access) to keep it organised, maintainable and easy to test.

Data is stored in JSON files in the `database/` folder. No separate database server is needed.

## 2. Technologies Used

- **Programming Language:** Python
- **User Interface:** Terminal (command-line menus)
- **Data Validation:** Pydantic
- **Password Security:** PBKDF2 password hashing
- **Data Storage:** JSON files
- **Testing:** pytest (white-box and CLI tests)
- **Development Environment:** PyCharm / VS Code
- **Version Control:** Git and GitHub

## 3. User Roles and Responsibilities

The system has four user roles.

| User Role | Assigned Team Member | Responsibilities |
|---|---|---|
| Asset Manager | Win | Manage IT asset records, assign and return assets, and maintain lifecycle and disposal information. |
| Employee | Franklin | View assigned IT assets and details, raise support and replacement requests, acknowledge receipt, report lost or stolen assets, request temporary loans, request returns, and submit condition feedback. |
| Auditor | Rohit | Review asset records, check compliance requirements, identify discrepancies and prepare audits. |
| System Administrator | Tino | Manage user accounts, roles and permissions, login, and system configuration. |

## 4. How to Run

```
pip install -r requirements.txt
python -m database.seed --reset
python cli.py
```


## 5. Running the Tests

```
python -m pytest tests/test_employees.py tests/cli tests/whitebox tests/test_user_service.py
```

### Asset Manager testing

From the repository root, set up a Python 3.12 environment and use a temporary directory for the test database.

```sh
python3.12 -m venv ../.venv-coursework
P=../.venv-coursework/bin/python
"$P" -m pip install -r scripts/story-requirements.txt
export PYTHONDONTWRITEBYTECODE=1
export ITAM_DATA_DIR=$(mktemp -d)
```

In the same shell, run all 864 Asset Manager tests across US-01 to US-09.

```sh
"$P" -m pytest -q --tb=short wkpk1/test/*/*/test_us0[1-9]_*.py
```

To run only US-06 (asset update), use this command instead.

```sh
"$P" -m pytest -q --tb=short wkpk1/test/*/*/test_us06_*.py
```

After testing, run `unset ITAM_DATA_DIR` in the same shell to restore the normal application database location.

See the [Asset Manager testing README](docs/testing/README.md) for details.
