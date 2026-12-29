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
- **Testing:** pytest (black-box, white-box, CLI, Z3 symbolic/concolic testing, and coverage.py)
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

### Extracting the Project Archive

Download the submitted `IT-Asset-Management.zip` archive. Use your operating system's extraction utility or run the following command on Linux from the download directory.

```bash
unzip IT-Asset-Management.zip
```

In PyCharm, open the extracted `IT-Asset-Management` folder containing `cli.py` and `requirements.txt`. Continue with the environment setup and launch instructions below.

Open the project in PyCharm and run the following commands
from the project root in the PyCharm Terminal to create and
activate a Python 3.12 virtual environment on Linux.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m database.seed
python cli.py
```

If PyCharm does not detect the virtual environment, select `.venv/bin/python`
as the existing interpreter. The seed command creates demonstration accounts
and sample asset records on first use.

For subsequent launches, run

```bash
source .venv/bin/activate
python cli.py
```

**Optional database reset** — This deletes existing runtime data, including
accounts and assets, and recreates the default demonstration dataset.

```bash
python -m database.seed --reset
```

### Seeded Demo Accounts

All demo accounts use the default password `Passw0rd!23` (configurable via `ITAM_SEED_PASSWORD`):

| Username | Role | Employee ID |
|---|---|---|
| `tino` | System Administrator | — |
| `win` | Asset Manager | — |
| `franklin` | Employee | `E001` |
| `rohit` | Auditor | — |

## 5. Running the Tests

### Run All Four Role Test Suites Together

Use a temporary database to preserve existing application data:

```bash
export ITAM_DATA_DIR="$(mktemp -d)"
python -m pytest -q --tb=short wkpk1/test tj158 rrm29/test fcn4/test
unset ITAM_DATA_DIR
```

### Asset Manager Testing

Follow [Section 4](#4-how-to-run) to set up the Python 3.12 environment and
install the root `requirements.txt`. With that environment activated, run
the following commands from the project root.

Use a temporary database to preserve existing application data:

```bash
export ITAM_DATA_DIR="$(mktemp -d)"
```

Run all 864 Asset Manager tests (US-01 to US-09):

```bash
python -m pytest -q --tb=short wkpk1/test/*/*/test_us0[1-9]_*.py
```

Run an individual user story, for example US-06 (Asset Update):

```bash
python -m pytest -q --tb=short wkpk1/test/*/*/test_us06_*.py
```

After testing, restore the default database location:

```bash
unset ITAM_DATA_DIR
```

For further details, see the
[Asset Manager Testing Guide](docs/testing/README.md).

### System Administrator Testing

Install the testing dependencies:

```bash
python -m pip install -r scripts/story-requirements.txt
```

Use a temporary database to preserve existing application data:

```bash
export ITAM_DATA_DIR="$(mktemp -d)"
```

Run all 484 System Administrator tests (US-20 to US-28 and service functions):

```bash
python -m pytest -q --tb=short tj158
```

Run an individual user story, for example US-20 (User Creation):

```bash
python -m pytest -q --tb=short tj158/test/*/*/test_us20_*.py
```

Measure statement and branch coverage across the System Administrator modules:

```bash
python -m coverage run --branch -m pytest -q tj158
python -m coverage report --include="services/user_service.py,services/auth_service.py,services/system_admin_service.py,database/user_repository.py,terminal/admin.py"
```

After testing, restore the default database location:

```bash
unset ITAM_DATA_DIR
```

For further details, see the
[System Administrator Testing Guide](docs/testing/README.md#system-administrator-testing).

### Auditor Testing

Install the testing dependencies:

```bash
python -m pip install -r requirements.txt
```

Run all 115 Auditor tests (US-29 to US-37):

```bash
python -m pytest -v rrm29/test
```

Run an individual technique folder, for example boundary value analysis:

```bash
python -m pytest -v rrm29/test/blackbox/boundary_value
```

Measure statement and branch coverage across the Auditor modules:

```bash
python -m coverage run --branch -m pytest rrm29/test
python -m coverage report -m services/auditor_service.py terminal/auditor.py
```

For further details, see the
[Auditor Testing Guide](rrm29/TESTING_GUIDE.md).

### Employee Testing

Install the testing dependencies:

```bash
python -m pip install -r requirements.txt
```

Run all 59 Employee tests (US-11 to US-19):

```bash
python -m pytest -v fcn4/test
```

Run an individual technique folder, for example boundary value analysis:

```bash
python -m pytest -v fcn4/test/blackbox/boundary_value
```

Measure statement and branch coverage across the Employee service module:

```bash
python -m coverage run --branch -m pytest fcn4/test
python -m coverage report -m services/employee_service.py
```

For further details, see the
[Employee Testing Guide](fcn4/TESTING_GUIDE.md).
