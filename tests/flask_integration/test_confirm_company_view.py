from uuid import UUID

from .base_test_case import ViewTestCase


class ConfirmCompanyViewTests(ViewTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.email = "new.company@test.test"
        self.password = "password123"
        self.company_generator.create_company(
            email=self.email, password=self.password, confirmed=False
        )
        self.url = f"/company/confirm/{self.token_service.generate_token(self.email)}"

    def test_that_logged_out_user_gets_redirected_to_company_login(self) -> None:
        response = self.client.get(self.url)
        assert response.location == "/company/login"

    def test_that_logged_out_user_stays_logged_out(self) -> None:
        self.client.get(self.url)
        assert self.get_logged_in_user() is None

    def test_that_logged_in_member_stays_logged_in(self) -> None:
        self.login_member()
        self.client.get(self.url)
        response = self.client.get("/member/dashboard")
        assert response.status_code == 200

    def test_that_other_logged_in_company_stays_logged_in(self) -> None:
        other_company = self.login_company()
        self.client.get(self.url)
        assert self.get_logged_in_user() == other_company

    def test_that_company_can_access_dashboard_after_confirming_and_logging_in(
        self,
    ) -> None:
        self.client.get(self.url)
        self.client.post(
            "/company/login", data=dict(email=self.email, password=self.password)
        )
        response = self.client.get("/company/dashboard")
        assert response.status_code == 200

    def get_logged_in_user(self) -> UUID | None:
        with self.client.session_transaction() as session:
            return session.get("user_id")
