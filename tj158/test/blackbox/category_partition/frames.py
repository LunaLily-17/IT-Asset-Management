"""Category-partition cases for the System Admin stories. Each case can be run on its own.

The cases below are written by hand from the story descriptions.
"""

FRAMES = {
    "creation": [
        {"Account": "New", "Details": "Valid", "Password": "Strong"},
        {"Account": "New", "Details": "Valid", "Password": "No password"},
        {"Account": "New", "Details": "Invalid email", "Password": "Strong"},
        {"Account": "New", "Details": "Unknown role", "Password": "Strong"},
        {"Account": "New", "Details": "Blank name", "Password": "Strong"},
        {"Account": "New", "Details": "Valid", "Password": "Weak"},
        {"Account": "Username taken", "Details": "Valid", "Password": "Strong"},
        {"Account": "Email taken", "Details": "Valid", "Password": "Strong"},
    ],
    "edit": [
        {"Target": "Existing", "Change": "Name", "Conflict": "None"},
        {"Target": "Existing", "Change": "Username", "Conflict": "None"},
        {"Target": "Existing", "Change": "Email", "Conflict": "None"},
        {"Target": "Existing", "Change": "Username", "Conflict": "Username taken"},
        {"Target": "Existing", "Change": "Email", "Conflict": "Email taken"},
        {"Target": "Existing", "Change": "Email", "Conflict": "Invalid email"},
        {"Target": "Missing", "Change": "Name", "Conflict": "None"},
    ],
    "roles": [
        {"Account": "Active", "Role": "Different"},
        {"Account": "Active", "Role": "Same"},
        {"Account": "Active", "Role": "Unknown"},
        {"Account": "Inactive", "Role": "Different"},
        {"Account": "Missing", "Role": "Different"},
    ],
    "backup": [
        {"Users": "Seeded", "Repeat": "Once"},
        {"Users": "Seeded", "Repeat": "Twice"},
        {"Users": "Extra user", "Repeat": "Twice"},
    ],
    "restore": [
        {"Backup": "Valid", "Confirm": "RESTORE"},
        {"Backup": "Valid", "Confirm": "Other"},
        {"Backup": "Edited", "Confirm": "RESTORE"},
        {"Backup": "Not JSON", "Confirm": "RESTORE"},
    ],
}


def generated(name):
    def decorate(cls):
        for index, choices in enumerate(FRAMES[name], 1):

            def execute(self, frame=choices):
                self.check_frame(frame)

            execute.__name__ = f"test_{name}_frame_{index:03d}"
            execute.__doc__ = str(choices)
            setattr(cls, execute.__name__, execute)
        return cls
    return decorate
