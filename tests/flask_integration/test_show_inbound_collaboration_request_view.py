from uuid import uuid4

from parameterized import parameterized

from tests.flask_integration.base_test_case import LogInUser, ViewTestCase


class IntegrationTests(ViewTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.url = "/company/show_inbound_collaboration_request"

    @parameterized.expand(
        [
            (LogInUser.accountant),
            (LogInUser.member),
        ]
    )
    def test_that_members_and_accountants_get_redirected(
        self, login: LogInUser
    ) -> None:
        self.login_user(login)
        assert self.client.get(self.url).status_code == 302

    def test_that_post_requests_are_rejected(self) -> None:
        self.login_company()
        assert self.client.post(self.url).status_code == 405

    def test_that_company_request_with_malformed_parameters_gets_404(self) -> None:
        self.login_company()
        url = self.url + "?collaboration_id=123&plan_id=456"
        assert self.client.get(url).status_code == 404

    def test_that_company_request_for_nonexisting_plan_and_collab_gets_404(
        self,
    ) -> None:
        self.login_company()
        url = self.url + f"?collaboration_id={uuid4()}&plan_id={uuid4()}"
        assert self.client.get(url).status_code == 404

    def test_that_company_request_for_existing_plan_and_collaboration_succeeds(
        self,
    ) -> None:
        self.login_company()
        plan = self.plan_generator.create_plan()
        collaboration = self.collaboration_generator.create_collaboration()
        url = self.url + f"?collaboration_id={collaboration}&plan_id={plan}"
        assert self.client.get(url).status_code == 200
