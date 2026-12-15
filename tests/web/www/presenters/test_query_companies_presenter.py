from uuid import uuid4

from parameterized import parameterized

from tests.base_test_case import BaseTestCase
from tests.datetime_service import datetime_utc
from tests.web.www.presenters.data_generators import QueriedCompanyGenerator
from workers_control.web.pagination import DEFAULT_PAGE_SIZE, PAGE_PARAMETER_NAME
from workers_control.web.www.presenters.query_companies_presenter import (
    QueryCompaniesPresenter,
)


class QueryCompaniesPresenterTests(BaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.queried_company_generator = self.injector.get(QueriedCompanyGenerator)
        self.presenter = self.injector.get(QueryCompaniesPresenter)
        self.session.login_member(uuid4())

    def test_empty_view_model_does_not_show_results(self) -> None:
        presentation = self.presenter.get_empty_view_model()
        self.assertFalse(presentation.show_results)

    def test_empty_view_model_does_not_show_pagination(self) -> None:
        presentation = self.presenter.get_empty_view_model()
        self.assertFalse(presentation.pagination.is_visible)

    def test_non_empty_interactor_response_leads_to_showing_results(self) -> None:
        response = self.queried_company_generator.get_response()
        presentation = self.presenter.present(response)
        self.assertTrue(presentation.show_results)

    def test_show_notification_when_no_results_are_found(self) -> None:
        response = self.queried_company_generator.get_response(queried_companies=[])
        self.presenter.present(response)
        self.assertTrue(self.notifier.warnings)

    def test_dont_show_notifications_when_results_are_found(self) -> None:
        response = self.queried_company_generator.get_response()
        self.presenter.present(response)
        self.assertFalse(self.notifier.warnings)

    def test_correct_company_url_is_shown(self) -> None:
        expected_company = self.queried_company_generator.get_company()
        expected_url = self.url_index.get_company_summary_url(
            company_id=expected_company.company_id
        )
        response = self.queried_company_generator.get_response([expected_company])
        view_model = self.presenter.present(response)
        url = view_model.results.rows[0].company_summary_url
        self.assertEqual(url, expected_url)

    def test_correct_company_name_is_shown(self) -> None:
        expected_name = "Company XYZ"
        expected_company = self.queried_company_generator.get_company(
            name=expected_name
        )
        response = self.queried_company_generator.get_response([expected_company])
        view_model = self.presenter.present(response)
        name = view_model.results.rows[0].company_name
        self.assertEqual(name, expected_name)

    def test_registration_date_is_formatted_as_day_month_year(self) -> None:
        company = self.queried_company_generator.get_company(
            registered_on=datetime_utc(2022, 1, 2)
        )
        response = self.queried_company_generator.get_response([company])
        view_model = self.presenter.present(response)
        self.assertEqual(view_model.results.rows[0].registered_on, "02.01.2022")


class PaginationTests(BaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.queried_company_generator = self.injector.get(QueriedCompanyGenerator)
        self.presenter = self.injector.get(QueryCompaniesPresenter)

    def test_that_with_only_1_company_in_response_no_page_links_are_returned(
        self,
    ) -> None:
        response = self.queried_company_generator.get_response(total_results=1)
        view_model = self.presenter.present(response)
        assert not view_model.pagination.is_visible

    def test_that_with_sufficient_companies_in_response_the_pagination_is_visible(
        self,
    ) -> None:
        companies_count = DEFAULT_PAGE_SIZE + 1
        response = self.queried_company_generator.get_response(
            total_results=companies_count
        )
        view_model = self.presenter.present(response)
        assert view_model.pagination.is_visible

    @parameterized.expand(
        [
            (1,),
            (2,),
            (3,),
        ]
    )
    def test_that_correct_pages_are_shown_as_currently_selected(
        self,
        page_number_in_query_string: int,
    ) -> None:
        self.request.set_arg(PAGE_PARAMETER_NAME, str(page_number_in_query_string))
        response = self.queried_company_generator.get_response()
        view_model = self.presenter.present(response)
        for index, page in enumerate(view_model.pagination.pages):
            if index == page_number_in_query_string - 1:
                assert page.is_current
            else:
                assert not page.is_current


class NavbarItemsTests(BaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.presenter = self.injector.get(QueryCompaniesPresenter)

    def test_navbar_shows_all_companies_as_current_page(self) -> None:
        items = self.presenter.create_navbar_items()
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].text, self.translator.gettext("All companies"))
        self.assertIsNone(items[0].url)
