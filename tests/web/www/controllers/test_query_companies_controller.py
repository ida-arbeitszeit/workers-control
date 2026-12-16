from __future__ import annotations

from tests.base_test_case import BaseTestCase
from tests.web.www.request import FakeRequest
from workers_control.core.interactors.query_companies import (
    CompanyFilter,
    QueryCompaniesRequest,
)
from workers_control.web.forms import QueryCompaniesForm
from workers_control.web.www.controllers.query_companies_controller import (
    QueryCompaniesController,
)


class QueryCompaniesControllerTestCase(BaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.controller = self.injector.get(QueryCompaniesController)

    def import_form(self, query_string: list[tuple[str, str]]) -> QueryCompaniesForm:
        form, _ = self.controller.import_form_data(
            FakeRequest(query_string=query_string)
        )
        return form

    def import_interactor_request(
        self, query_string: list[tuple[str, str]]
    ) -> QueryCompaniesRequest:
        _, interactor_request = self.controller.import_form_data(
            FakeRequest(query_string=query_string)
        )
        return interactor_request


class QueryCompaniesControllerTests(QueryCompaniesControllerTestCase):
    def test_that_empty_query_string_translates_to_no_query_string_in_request(
        self,
    ) -> None:
        request = self.import_interactor_request([("search", "")])
        self.assertIsNone(request.query_string)

    def test_that_a_query_string_is_taken_as_the_literal_string_in_request(
        self,
    ) -> None:
        request = self.import_interactor_request([("search", "test")])
        self.assertEqual(request.query_string, "test")

    def test_that_leading_and_trailing_whitespaces_are_ignored(self) -> None:
        request = self.import_interactor_request([("search", " test  ")])
        self.assertEqual(request.query_string, "test")
        request = self.import_interactor_request([("search", "   ")])
        self.assertIsNone(request.query_string)

    def test_that_name_choice_produces_requests_filter_by_company_name(self) -> None:
        request = self.import_interactor_request([("select", "Name")])
        self.assertEqual(request.filter_category, CompanyFilter.by_name)

    def test_that_email_choice_produces_requests_filter_by_email(
        self,
    ) -> None:
        request = self.import_interactor_request([("select", "Email")])
        self.assertEqual(request.filter_category, CompanyFilter.by_email)

    def test_that_random_string_produces_requests_filter_by_name(
        self,
    ) -> None:
        request = self.import_interactor_request([("select", "awqwrndaj")])
        self.assertEqual(request.filter_category, CompanyFilter.by_name)

    def test_that_default_request_model_includes_no_search_query(
        self,
    ) -> None:
        request = self.import_interactor_request([])
        self.assertIsNone(request.query_string)

    def test_that_default_request_filters_by_name(self) -> None:
        request = self.import_interactor_request([])
        self.assertEqual(request.filter_category, CompanyFilter.by_name)


class FormTests(QueryCompaniesControllerTestCase):
    def test_that_default_form_has_default_values(self) -> None:
        form = self.import_form([])
        self.assertEqual(
            form,
            QueryCompaniesForm(search_value="", select_value="Name"),
        )

    def test_that_submitted_values_are_shown_in_form(self) -> None:
        form = self.import_form([("search", " test "), ("select", "Email")])
        self.assertEqual(
            form,
            QueryCompaniesForm(search_value=" test ", select_value="Email"),
        )

    def test_that_unknown_filter_is_shown_as_default_in_form(self) -> None:
        form = self.import_form([("select", "awqwrndaj")])
        self.assertEqual(form.select_value, "Name")


class PaginationTests(QueryCompaniesControllerTestCase):
    def test_if_no_page_is_specified_in_query_args_use_offset_of_0(
        self,
    ) -> None:
        interactor_request = self.import_interactor_request([])
        assert interactor_request.offset == 0

    def test_that_page_two_has_an_offset_of_15(self) -> None:
        interactor_request = self.import_interactor_request([("page", "2")])
        assert interactor_request.offset == 15

    def test_that_offset_0_is_assumed_if_no_valid_integer_is_specified_as_page(
        self,
    ) -> None:
        interactor_request = self.import_interactor_request([("page", "123abc")])
        assert interactor_request.offset == 0

    def test_that_offset_is_150_for_page_11(self) -> None:
        interactor_request = self.import_interactor_request([("page", "11")])
        assert interactor_request.offset == 150

    def test_that_limit_is_15(self) -> None:
        interactor_request = self.import_interactor_request([])
        assert interactor_request.limit == 15
