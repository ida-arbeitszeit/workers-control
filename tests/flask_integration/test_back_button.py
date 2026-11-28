from tests.data_generators import CollaborationGenerator

from .base_test_case import ViewTestCase

BACK_BUTTON = 'data-type="back-button"'


class BackButtonTests(ViewTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.login_member()

    def test_that_plan_details_page_has_back_button(self) -> None:
        plan = self.plan_generator.create_plan()
        response = self.client.get(f"/user/plan_details/{plan}")
        assert BACK_BUTTON in response.text

    def test_that_company_summary_page_has_back_button(self) -> None:
        company = self.company_generator.create_company()
        response = self.client.get(f"/user/company_summary/{company}")
        assert BACK_BUTTON in response.text

    def test_that_collaboration_summary_page_has_back_button(self) -> None:
        collab = self.injector.get(CollaborationGenerator).create_collaboration()
        response = self.client.get(f"/user/collaboration_summary/{collab}")
        assert BACK_BUTTON in response.text

    def test_that_dashboard_has_no_back_button(self) -> None:
        response = self.client.get("/member/dashboard")
        assert response.status_code == 200
        assert BACK_BUTTON not in response.text
