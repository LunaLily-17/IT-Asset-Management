# IT Asset Management System

## 1. Project Overview

The **IT Asset Management System** is a Python terminal application for managing IT assets, assigning assets to employees, system administration and auditing.

The application is run from the command line with `python cli.py`. Users log in with a username and password and see a menu based on their role.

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
| Employee | Franklin | View assigned assets, acknowledge asset assignments and provide information about asset returns. |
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
python -m pytest tests/test_user_service.py tests/whitebox tests/cli
```
