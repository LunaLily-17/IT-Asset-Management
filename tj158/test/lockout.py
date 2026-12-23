"""Shared helpers for repeated failed logins (#26)."""

from datetime import datetime, timedelta, timezone

from services import auth_service as auth
from tj158.test.authentication import Authentication, outcome

START = datetime(2026, 12, 1, 9, 0, tzinfo=timezone.utc)


class Lockout(Authentication):
    def fail(self, username="alex", times=1, now=START, password="Wrong1234"):
        results = []
        for _ in range(times):
            results.append(outcome(self.users, username, password, now))
        return results

    def locked_names(self, now=START):
        return sorted(u.username for u in self.users.list_locked_users(now.isoformat()))

    def after(self, minutes):
        return START + timedelta(minutes=minutes)
