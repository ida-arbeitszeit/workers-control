from uuid import uuid4

from tests.base_test_case import BaseTestCase
from workers_control.web.www.authentication import (
    AccountantAuthenticator,
    CompanyAuthenticator,
    MemberAuthenticator,
)


class MemberAuthenticatorTests(BaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.authenticator = self.injector.get(MemberAuthenticator)

    def test_company_stays_logged_in(self) -> None:
        self.session.login_company(self.company_generator.create_company())
        self.authenticator.redirect_user_to_member_login()
        assert self.session.get_current_user()

    def test_member_that_does_not_exist_is_logged_out(self) -> None:
        self.session.login_member(uuid4())
        self.authenticator.redirect_user_to_member_login()
        assert not self.session.get_current_user()


class CompanyAuthenticatorTests(BaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.authenticator = self.injector.get(CompanyAuthenticator)

    def test_member_stays_logged_in(self) -> None:
        self.session.login_member(self.member_generator.create_member())
        self.authenticator.redirect_user_to_company_login()
        assert self.session.get_current_user()

    def test_company_that_does_not_exist_is_logged_out(self) -> None:
        self.session.login_company(uuid4())
        self.authenticator.redirect_user_to_company_login()
        assert not self.session.get_current_user()


class AccountantAuthenticatorTests(BaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.authenticator = self.injector.get(AccountantAuthenticator)

    def test_member_stays_logged_in(self) -> None:
        self.session.login_member(self.member_generator.create_member())
        self.authenticator.redirect_unauthenticated_user_to_start_page()
        assert self.session.get_current_user()
