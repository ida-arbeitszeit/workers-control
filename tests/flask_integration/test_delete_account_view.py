from parameterized import parameterized

from .base_test_case import LogInUser, ViewTestCase

URL = "/user/delete-account"


class DeleteAccountViewTests(ViewTestCase):
    @parameterized.expand(
        [
            (LogInUser.member,),
            (LogInUser.company,),
            (LogInUser.accountant,),
        ]
    )
    def test_that_authenticated_users_can_access_the_view(
        self, login: LogInUser
    ) -> None:
        self.assert_response_has_expected_code(
            url=URL,
            method="GET",
            expected_code=200,
            login=login,
        )

    def test_that_unauthenticated_user_is_redirected(self) -> None:
        self.assert_response_has_expected_code(
            url=URL,
            method="GET",
            expected_code=302,
            login=None,
        )
