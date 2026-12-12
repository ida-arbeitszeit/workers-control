from decimal import Decimal
from uuid import UUID, uuid4

from parameterized import parameterized

from workers_control.core.interactors.invite_worker_to_company import (
    InviteWorkerToCompanyInteractor,
)
from workers_control.core.interactors.send_accountant_registration_token import (
    SendAccountantRegistrationTokenInteractor,
)
from workers_control.core.records import ConsumptionType

from .base_test_case import ViewTestCase


class PlotUrlIndexTests(ViewTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.company = self.login_company()

    def test_url_for_barplot_for_means_of_productions_returns_png(self) -> None:
        url = self.url_index.get_global_barplot_for_means_of_production_url(
            planned_means=Decimal("10"),
            planned_resources=Decimal("5"),
            planned_work=Decimal("20"),
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "image/png")

    def test_url_for_barplot_for_plans_returns_png(self) -> None:
        url = self.url_index.get_global_barplot_for_plans_url(
            productive_plans=10, public_plans=5
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "image/png")

    def test_url_for_lineplot_for_companies_own_prd_account_returns_png(self) -> None:
        url = self.url_index.get_line_plot_of_company_prd_account(
            company_id=self.company
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "image/png")

    def test_url_for_lineplot_for_companies_own_r_account_returns_png(self) -> None:
        url = self.url_index.get_line_plot_of_company_r_account(company_id=self.company)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "image/png")

    def test_url_for_lineplot_for_companies_own_p_account_returns_png(self) -> None:
        url = self.url_index.get_line_plot_of_company_p_account(company_id=self.company)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "image/png")

    def test_url_for_lineplot_for_companies_own_a_account_returns_png(self) -> None:
        url = self.url_index.get_line_plot_of_company_a_account(company_id=self.company)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "image/png")

    def test_url_for_payout_factor_details_bar_plot_returns_png(self) -> None:
        url = self.url_index.get_payout_factor_details_bar_plot_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "image/png")


class GeneralUrlIndexTests(ViewTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.invite_worker_to_company_interactor = self.injector.get(
            InviteWorkerToCompanyInteractor
        )
        self.invite_accountant_interactor = self.injector.get(
            SendAccountantRegistrationTokenInteractor
        )

    def test_invite_url_for_existing_invite_leads_to_functional_url_for_member(
        self,
    ) -> None:
        member = self.login_member()
        invite_id = self._create_invite(member)
        url = self.url_index.get_work_invite_url(invite_id)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    @parameterized.expand([True, False])
    def test_url_for_answering_existing_work_invite_leads_to_functional_url(
        self, is_absolute: bool
    ) -> None:
        member = self.login_member()
        invite_id = self._create_invite(member)
        url = self.url_index.get_answer_company_work_invite_url(
            invite_id=invite_id, is_absolute=is_absolute
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_plan_details_url_for_existing_plan_leads_to_functional_url(
        self,
    ) -> None:
        self.login_company()
        plan = self.plan_generator.create_plan()
        url = self.url_index.get_plan_details_url(plan)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_can_create_valid_url_from_valid_token(self) -> None:
        token = self.token_service.generate_token("test text")
        url = self.url_index.get_accountant_invitation_url(token=token)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_that_draft_details_url_leads_to_200_response_for_existing_draft(
        self,
    ) -> None:
        company = self.login_company()
        draft = self.plan_generator.draft_plan(planner=company)
        url = self.url_index.get_draft_details_url(draft_id=draft)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_collab_summary_url_for_existing_collab_leads_to_functional_url_for_companies(
        self,
    ) -> None:
        self.login_company()
        collab = self.collaboration_generator.create_collaboration()
        url = self.url_index.get_collab_summary_url(collab)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_collab_summary_url_for_existing_collab_leads_to_functional_url_for_member(
        self,
    ) -> None:
        self.login_member()
        collab = self.collaboration_generator.create_collaboration()
        url = self.url_index.get_collab_summary_url(collab)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_collab_summary_url_for_existing_collab_leads_to_functional_url_for_accountant(
        self,
    ) -> None:
        self.login_accountant()
        collab = self.collaboration_generator.create_collaboration()
        url = self.url_index.get_collab_summary_url(collab)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_list_coordinations_url_for_existing_collab_leads_to_functional_url_for_companies(
        self,
    ) -> None:
        self.login_company()
        collab = self.collaboration_generator.create_collaboration()
        url = self.url_index.get_list_of_coordinators_url(collab)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_list_coordinations_url_for_existing_collab_leads_to_functional_url_for_member(
        self,
    ) -> None:
        self.login_member()
        collab = self.collaboration_generator.create_collaboration()
        url = self.url_index.get_list_of_coordinators_url(collab)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_list_coordinations_url_for_existing_collab_leads_to_functional_url_for_accountant(
        self,
    ) -> None:
        self.login_accountant()
        collab = self.collaboration_generator.create_collaboration()
        url = self.url_index.get_list_of_coordinators_url(collab)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_show_inbound_collaboration_request_leads_to_functional_url(self) -> None:
        self.login_company()
        plan_id = self.plan_generator.create_plan()
        collaboration_id = self.collaboration_generator.create_collaboration()
        url = self.url_index.get_show_inbound_collaboration_request_url(
            collaboration_id=collaboration_id, plan_id=plan_id
        )
        assert self.client.get(url).status_code == 200

    def test_accept_collaboration_url_rejects_get_method(self) -> None:
        self.login_company()
        url = self.url_index.get_accept_collaboration_request_url()
        assert self.client.get(url).status_code == 405

    def test_deny_collaboration_url_rejects_get_method(self) -> None:
        self.login_company()
        url = self.url_index.get_deny_collaboration_request_url()
        assert self.client.get(url).status_code == 405

    def test_company_summary_url_for_existing_company_leads_to_functional_url_for_company(
        self,
    ) -> None:
        self.login_company()
        company = self.company_generator.create_company_record()
        url = self.url_index.get_company_summary_url(company_id=company.id)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_company_summary_url_for_existing_company_leads_to_functional_url_for_member(
        self,
    ) -> None:
        self.login_member()
        company = self.company_generator.create_company_record()
        url = self.url_index.get_company_summary_url(company_id=company.id)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_company_summary_url_for_existing_company_leads_to_functional_url_for_accountant(
        self,
    ) -> None:
        self.login_accountant()
        company = self.company_generator.create_company_record()
        url = self.url_index.get_company_summary_url(company_id=company.id)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def _create_invite(self, member: UUID) -> UUID:
        company = self.company_generator.create_company_record()
        response = self.invite_worker_to_company_interactor.invite_worker(
            InviteWorkerToCompanyInteractor.Request(
                company=company.id,
                worker=member,
            )
        )
        assert response.invite_id
        return response.invite_id

    def test_url_for_registering_private_consumption_leads_to_functional_url_without_parameters(
        self,
    ) -> None:
        self.login_member()
        url = self.url_index.get_register_private_consumption_url(
            amount=None, plan_id=None
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_url_for_registering_private_consumption_leads_to_functional_url_with_parameters(
        self,
    ) -> None:
        self.login_member()
        plan = self.plan_generator.create_plan()
        url = self.url_index.get_register_private_consumption_url(
            amount=1, plan_id=plan
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_url_for_my_private_consumptions_leads_to_functional_url(self) -> None:
        self.login_member()
        url = self.url_index.get_my_private_consumptions_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_url_for_company_consumptions_leads_to_functional_url(self) -> None:
        self.login_company()
        url = self.url_index.get_company_consumptions_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_url_for_register_hours_worked_leads_to_functional_url(self) -> None:
        self.login_company()
        url = self.url_index.get_register_hours_worked_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_url_for_registered_hours_worked_leads_to_functional_url(self) -> None:
        self.login_company()
        url = self.url_index.get_registered_hours_worked_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_url_for_registration_of_productive_consumption_leads_to_functional_url_without_params_provided(
        self,
    ) -> None:
        self.login_company()
        url = self.url_index.get_register_productive_consumption_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_url_for_registration_of_productive_consumption_leads_to_functional_url_with_params_provided(
        self,
    ) -> None:
        self.login_company()
        url = self.url_index.get_register_productive_consumption_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_url_for_registration_of_productive_consumption_leads_to_functional_url(
        self,
    ) -> None:
        self.login_company()
        plan = self.plan_generator.create_plan()
        url = self.url_index.get_register_productive_consumption_url(
            plan_id=plan,
            amount=3,
            consumption_type=ConsumptionType.means_of_prod,
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_request_collab_url_leads_to_functional_url(
        self,
    ) -> None:
        self.login_company()
        url = self.url_index.get_request_collab_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_delete_draft_url_does_not_produce_404(
        self,
    ) -> None:
        self.login_company()
        url = self.url_index.get_delete_draft_url(uuid4())
        response = self.client.get(url)
        self.assertNotEqual(response.status_code, 404)

    def test_my_plans_url_leads_to_functional_url(
        self,
    ) -> None:
        self.login_company()
        url = self.url_index.get_my_plans_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_my_plan_drafts_url_leads_to_functional_url(
        self,
    ) -> None:
        self.login_company()
        url = self.url_index.get_my_plan_drafts_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_post_request_to_file_plan_url_leads_to_functional_url(
        self,
    ) -> None:
        self.login_company()
        url = self.url_index.get_file_plan_url(uuid4())
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)

    def test_create_draft_url_leads_to_functional_url(
        self,
    ) -> None:
        self.login_company()
        url = self.url_index.get_create_draft_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_query_companies_url_leads_to_functional_url(
        self,
    ) -> None:
        self.login_member()
        url = self.url_index.get_query_companies_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_unconfirmed_member_url_leads_to_function_route(self) -> None:
        self.login_member()
        url = self.url_index.get_unconfirmed_member_url()
        response = self.client.get(url)
        assert response.status_code < 400

    def test_renew_plan_url_for_existing_plan_leads_to_functional_url(
        self,
    ) -> None:
        self.login_company()
        plan = self.plan_generator.create_plan()
        url = self.url_index.get_renew_plan_url(plan)
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)

    def test_request_coordination_transfer_url_for_existing_collab_leads_to_functional_url(
        self,
    ) -> None:
        self.login_company()
        collab = self.collaboration_generator.create_collaboration()
        url = self.url_index.get_request_coordination_transfer_url(collab)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_get_request_to_show_coordination_transfer_request_url_leads_to_functional_url(
        self,
    ) -> None:
        current_user = self.login_company()
        collab_id = self.collaboration_generator.create_collaboration(
            coordinator=current_user
        )
        transfer_request_id = self.coordination_transfer_request_generator.create_coordination_transfer_request(
            requester=current_user, collaboration=collab_id
        )
        url = self.url_index.get_show_coordination_transfer_request_url(
            transfer_request_id
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_post_request_by_assignated_candidate_to_show_coordination_transfer_request_url_leads_to_functional_url(
        self,
    ) -> None:
        candidate = self.login_company()
        coordinator = self.company_generator.create_company()
        collab_id = self.collaboration_generator.create_collaboration(
            coordinator=coordinator
        )
        transfer_request_id = self.coordination_transfer_request_generator.create_coordination_transfer_request(
            requester=coordinator, collaboration=collab_id, candidate=candidate
        )
        url = self.url_index.get_show_coordination_transfer_request_url(
            transfer_request_id
        )
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)

    def test_get_request_to_company_accounts_url_leads_to_functional_url_if_company_exists(
        self,
    ) -> None:
        self.login_company()
        company = self.company_generator.create_company()
        url = self.url_index.get_company_accounts_url(company_id=company)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_company_account_p_leads_to_functional_url_if_company_exists(
        self,
    ) -> None:
        self.login_company()
        company = self.company_generator.create_company()
        url = self.url_index.get_company_account_p_url(company_id=company)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_company_account_r_leads_to_functional_url(
        self,
    ) -> None:
        self.login_company()
        company = self.company_generator.create_company()
        url = self.url_index.get_company_account_r_url(company_id=company)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_company_account_a_leads_to_functional_url(
        self,
    ) -> None:
        self.login_company()
        company = self.company_generator.create_company()
        url = self.url_index.get_company_account_a_url(company_id=company)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_company_account_prd_leads_to_functional_url(
        self,
    ) -> None:
        self.login_company()
        company = self.company_generator.create_company()
        url = self.url_index.get_company_account_prd_url(company_id=company)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_account_psf_leads_to_functional_url(
        self,
    ) -> None:
        self.login_member()
        url = self.url_index.get_account_psf_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_request_email_change_url_leads_to_functional_url(
        self,
    ) -> None:
        self.login_member()
        url = self.url_index.get_request_change_email_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_change_user_name_url_leads_to_functional_url(
        self,
    ) -> None:
        self.login_member()
        url = self.url_index.get_change_user_name_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_delete_account_url_leads_to_functional_url(self) -> None:
        self.login_member()
        url = self.url_index.get_delete_account_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_that_get_member_login_url_returns_a_valid_url(self) -> None:
        url = self.url_index.get_member_login_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_that_get_remove_worker_from_company_url_returns_a_valid_url(self) -> None:
        self.login_company()
        url = self.url_index.get_remove_worker_from_company_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_that_get_pending_work_invites_url_returns_a_valid_url(self) -> None:
        self.login_company()
        url = self.url_index.get_pending_work_invites_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_that_payout_factor_details_url_leads_to_functional_url(self) -> None:
        self.login_member()
        url = self.url_index.get_payout_factor_details_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_that_global_statistics_url_leads_to_functional_url(self) -> None:
        self.login_member()
        url = self.url_index.get_global_statistics_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_that_basic_service_url_leads_to_functional_url(self) -> None:
        self.login_member()
        basic_service_id = self.basic_service_generator.create_basic_service()
        url = self.url_index.get_basic_service_url(basic_service_id=basic_service_id)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_that_get_plan_review_url_leads_to_functional_url(self) -> None:
        self.login_accountant()
        plan = self.plan_generator.create_plan()
        url = self.url_index.get_plan_review_url(plan_id=plan)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_that_my_basic_services_url_leads_to_functional_url(self) -> None:
        self.login_member()
        url = self.url_index.get_my_basic_services_url()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
