from __future__ import annotations

from functools import wraps
from typing import Any, Callable

from sqlalchemy.exc import IntegrityError

from workers_control.core import records
from workers_control.db.db import Database

from .repositories import AccountingRepository

__all__ = [
    "AccountingRepository",
    "commit_changes",
    "retry_once_on_integrity_error",
]


def get_social_accounting(
    accounting_repo: AccountingRepository,
) -> records.SocialAccounting:
    return accounting_repo.get_or_create_social_accounting()


def commit_changes(function: Callable) -> Callable:
    @wraps(function)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        result = function(*args, **kwargs)
        Database().session.commit()
        return result

    return wrapper


def retry_once_on_integrity_error(function: Callable) -> Callable:
    """Recover from a concurrent request having inserted the same row."""

    @wraps(function)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            return function(*args, **kwargs)
        except IntegrityError:
            Database().session.rollback()
            return function(*args, **kwargs)

    return wrapper
