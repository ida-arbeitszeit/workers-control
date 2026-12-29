from sqlalchemy.exc import IntegrityError

from tests.db.base_test_case import DatabaseTestCase
from workers_control.db import retry_once_on_integrity_error


class RetryOnceOnIntegrityErrorTests(DatabaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.number_of_calls = 0

    def test_that_successful_function_is_called_only_once(self) -> None:
        assert self.fail_n_times(0) == "result"
        assert self.number_of_calls == 1

    def test_that_function_is_called_again_after_integrity_error(self) -> None:
        assert self.fail_n_times(1) == "result"
        assert self.number_of_calls == 2

    def test_that_second_integrity_error_is_raised(self) -> None:
        with self.assertRaises(IntegrityError):
            self.fail_n_times(2)
        assert self.number_of_calls == 2

    def test_that_other_errors_are_raised_without_calling_function_again(self) -> None:
        with self.assertRaises(ValueError):
            self.raise_value_error()
        assert self.number_of_calls == 1

    def test_that_changes_of_failed_call_are_rolled_back(self) -> None:
        self.create_member_and_fail_on_first_call()
        assert len(self.database_gateway.get_members()) == 1

    @retry_once_on_integrity_error
    def fail_n_times(self, n: int) -> str:
        self.number_of_calls += 1
        if self.number_of_calls <= n:
            raise self.create_integrity_error()
        return "result"

    @retry_once_on_integrity_error
    def raise_value_error(self) -> None:
        self.number_of_calls += 1
        raise ValueError()

    @retry_once_on_integrity_error
    def create_member_and_fail_on_first_call(self) -> None:
        self.number_of_calls += 1
        self.member_generator.create_member()
        if self.number_of_calls == 1:
            raise self.create_integrity_error()

    def create_integrity_error(self) -> IntegrityError:
        return IntegrityError(statement=None, params=None, orig=Exception())
