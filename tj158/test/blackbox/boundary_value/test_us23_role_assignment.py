import pytest

from services import system_admin_service as admin
from services.user_service import VALID_ROLES


@pytest.mark.parametrize("role", sorted(VALID_ROLES))
def test_each_defined_role_is_accepted(users, role):
    changed = users.assign_role(3, role, performed_by="1")
    assert changed.role == role


@pytest.mark.parametrize("role", ["", " ", "employee", "Admin", "Manager", None])
def test_roles_outside_the_defined_set(users, role):
    with pytest.raises(ValueError):
        users.assign_role(3, role, performed_by="1")
    assert users.get_user(3).role == "Employee"


@pytest.mark.parametrize("choice,expected", [("1", "Asset Manager"), ("4", "System Administrator")])
def test_menu_choice_limits(cli, users, choice, expected):
    _, output = cli("1", "7", "3", choice, "0", "0")
    assert f"franklin is now a {expected}." in output
    assert users.get_by_username("franklin").role == expected


def test_menu_choice_above_limit_reprompts(cli, users):
    _, output = cli("1", "7", "3", "5", "2", "0", "0")
    assert "Choose a number from 1 to 4." in output
    assert users.get_by_username("franklin").role == "Employee"


def test_permission_list_needs_one_entry(seeded):
    from pydantic import ValidationError
    from models.system_admin_schema import PermissionUpdate

    with pytest.raises(ValidationError):
        PermissionUpdate(permissions=[])
    assert PermissionUpdate(permissions=["asset:read"]).permissions == ["asset:read"]
    assert admin.get_role_permissions("Employee")["permissions"]
