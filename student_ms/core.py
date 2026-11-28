"""Shared plumbing for the Student Management System.

The project deliberately uses only the Python standard library: the HTTP server,
the SQLite driver and the JSON encoder are all built in, so the application can
be started on any machine that has Python 3.10+ with no installation step.
This module contains the four pieces every feature needs:

* ``ApiError``   -- an error the HTTP layer knows how to serialise;
* validation helpers -- one place where input rules are enforced;
* ``Router``     -- a 60-line regular-expression router;
* small utilities -- timestamps and query-string access.
"""
from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any, Callable


# --------------------------------------------------------------------------- #
# Errors and time
# --------------------------------------------------------------------------- #
class ApiError(Exception):
    """An expected failure, rendered as ``{"error": message}``."""

    def __init__(self, status: int, message: str, field: str | None = None):
        super().__init__(message)
        self.status = status
        self.message = message
        self.field = field


def utcnow() -> str:
    """A compact ISO-8601 timestamp used for every ``created_at`` column."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# --------------------------------------------------------------------------- #
# Query-string helpers
# --------------------------------------------------------------------------- #
def first(query: dict[str, list[str]], key: str, default: str | None = None) -> str | None:
    values = query.get(key)
    return values[0] if values else default


def as_int(value: Any) -> int | None:
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


# --------------------------------------------------------------------------- #
# Validation helpers
# --------------------------------------------------------------------------- #
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


def text(
    payload: dict[str, Any],
    field: str,
    label: str | None = None,
    *,
    max_length: int = 120,
    required: bool = True,
    default: str = "",
) -> str:
    """Read a trimmed string and enforce its length.

    ``required`` controls whether an empty value is accepted.  A blank value is
    always an error for required fields, which is what the acceptance criteria
    of the user stories ask for.
    """
    label = label or field.replace("_", " ").capitalize()
    raw = payload.get(field, default)
    if raw is None:
        raw = default
    if not isinstance(raw, str):
        raise ApiError(400, f"{label} must be text.", field)
    value = " ".join(raw.split())
    if required and not value:
        raise ApiError(400, f"{label} is required.", field)
    if len(value) > max_length:
        raise ApiError(400, f"{label} must be at most {max_length} characters.", field)
    return value


def integer(
    payload: dict[str, Any],
    field: str,
    label: str | None = None,
    *,
    minimum: int = 1,
    maximum: int = 99,
) -> int:
    label = label or field.replace("_", " ").capitalize()
    value = as_int(payload.get(field))
    if value is None:
        raise ApiError(400, f"{label} must be a whole number.", field)
    if not minimum <= value <= maximum:
        raise ApiError(400, f"{label} must be between {minimum} and {maximum}.", field)
    return value


def score(payload: dict[str, Any], field: str = "score") -> float:
    try:
        value = float(payload.get(field))
    except (TypeError, ValueError):
        raise ApiError(400, "Score must be a number between 0 and 20.", field)
    if not 0 <= value <= 20:
        raise ApiError(400, "Score must be between 0 and 20.", field)
    return round(value, 2)


def email(payload: dict[str, Any], field: str = "email") -> str:
    value = text(payload, field, "Email", max_length=160)
    if not EMAIL_RE.match(value):
        raise ApiError(400, "Email address is not valid.", field)
    return value.lower()


# --------------------------------------------------------------------------- #
# Router
# --------------------------------------------------------------------------- #
Handler = Callable[[Any, list[Any], dict[str, list[str]], dict[str, Any] | None],
                   tuple[int, Any]]


class Router:
    """Maps ``METHOD /path`` to a handler using named-free regular expressions.

    Each feature module calls :meth:`add` in its ``register`` function; the list
    of modules is kept in ``student_ms/features/__init__.py``.  A feature can
    therefore be added by creating one file and appending one import, which is
    exactly what the branch-per-story workflow does.
    """

    def __init__(self) -> None:
        self._routes: list[tuple[str, re.Pattern[str], Handler]] = []

    def add(self, method: str, pattern: str, handler: Handler) -> None:
        self._routes.append((method.upper(), re.compile(f"^{pattern}$"), handler))

    def dispatch(
        self,
        method: str,
        path: str,
        query: dict[str, list[str]],
        body: dict[str, Any] | None,
        conn: Any,
    ) -> tuple[int, Any]:
        method = method.upper()
        path = path.rstrip("/") or "/"
        path_matched = False
        for route_method, pattern, handler in self._routes:
            match = pattern.match(path)
            if not match:
                continue
            path_matched = True
            if route_method != method:
                continue
            params: list[Any] = []
            for group in match.groups():
                params.append(int(group) if group.isdigit() else group)
            return handler(conn, params, query, body or {})
        if path_matched:
            raise ApiError(405, f"{method} is not supported on {path}.")
        raise ApiError(404, f"No endpoint matches {method} {path}.")
