from collections.abc import Generator
from contextlib import contextmanager
from typing import Any
from unittest.mock import patch
from uuid import UUID, uuid4


@contextmanager
def first_lookup_by_id_finds_nothing(query_result_class: type[Any]) -> Generator[None]:
    """Simulate that the same form is submitted twice at the same time.

    Both requests then look for the record before the other one has saved
    it, so neither finds it.  In a test, requests run one after the other
    and the second one would always find the record.  That is why its first
    lookup is made to find nothing.
    """
    original_with_id = query_result_class.with_id
    is_first_lookup = True

    def with_id(self: Any, id_: UUID) -> Any:
        nonlocal is_first_lookup
        if is_first_lookup:
            is_first_lookup = False
            return original_with_id(self, uuid4())
        return original_with_id(self, id_)

    with patch.object(query_result_class, "with_id", with_id):
        yield
