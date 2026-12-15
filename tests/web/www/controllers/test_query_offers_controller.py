from __future__ import annotations

from tests.base_test_case import BaseTestCase
from tests.web.www.request import FakeRequest
from workers_control.core.interactors.query_offers import (
    OfferFilter,
    OfferSorting,
    QueryOffersRequest,
)
from workers_control.web.forms import QueryOffersForm
from workers_control.web.www.controllers.query_offers_controller import (
    QueryOffersController,
)


class QueryOffersControllerTestCase(BaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.controller = self.injector.get(QueryOffersController)

    def import_form(self, query_string: list[tuple[str, str]]) -> QueryOffersForm:
        form, _ = self.controller.import_form_data(
            FakeRequest(query_string=query_string)
        )
        return form

    def import_interactor_request(
        self, query_string: list[tuple[str, str]]
    ) -> QueryOffersRequest:
        _, interactor_request = self.controller.import_form_data(
            FakeRequest(query_string=query_string)
        )
        return interactor_request


class QueryOffersControllerTests(QueryOffersControllerTestCase):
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

    def test_that_offer_id_choice_produces_requests_filter_by_offer_id(self) -> None:
        request = self.import_interactor_request([("select", "offer_id")])
        self.assertEqual(request.filter_category, OfferFilter.by_offer_id)

    def test_that_offer_name_choice_produces_requests_filter_by_offer_name(
        self,
    ) -> None:
        request = self.import_interactor_request([("select", "offer_name")])
        self.assertEqual(request.filter_category, OfferFilter.by_offer_name)

    def test_that_random_filter_string_falls_back_to_filter_by_offer_name(
        self,
    ) -> None:
        request = self.import_interactor_request([("select", "awqwrndaj")])
        self.assertEqual(request.filter_category, OfferFilter.by_offer_name)

    def test_that_default_request_model_includes_no_search_query(
        self,
    ) -> None:
        request = self.import_interactor_request([])
        self.assertIsNone(request.query_string)

    def test_that_default_request_filters_by_offer_name(self) -> None:
        request = self.import_interactor_request([])
        self.assertEqual(request.filter_category, OfferFilter.by_offer_name)

    def test_that_empty_sorting_field_results_in_sorting_by_activation_date(
        self,
    ) -> None:
        request = self.import_interactor_request([])
        self.assertEqual(request.sorting_category, OfferSorting.by_activation)

    def test_that_nonexisting_sorting_field_results_in_sorting_by_activation_date(
        self,
    ) -> None:
        request = self.import_interactor_request([("radio", "somethingjsbjbsd")])
        self.assertEqual(request.sorting_category, OfferSorting.by_activation)

    def test_that_provider_name_in_sorting_field_results_in_sorting_by_provider_name(
        self,
    ) -> None:
        request = self.import_interactor_request([("radio", "provider_name")])
        self.assertEqual(request.sorting_category, OfferSorting.by_provider_name)

    def test_that_default_request_excludes_expired_plans(
        self,
    ) -> None:
        request = self.import_interactor_request([])
        self.assertFalse(request.include_expired_plans)

    def test_that_default_request_includes_basic_services(
        self,
    ) -> None:
        request = self.import_interactor_request([])
        self.assertTrue(request.include_basic_services)

    def test_that_request_with_only_page_specified_includes_basic_services(
        self,
    ) -> None:
        request = self.import_interactor_request([("page", "2")])
        self.assertTrue(request.include_basic_services)

    def test_that_request_with_only_page_specified_excludes_expired_plans(
        self,
    ) -> None:
        request = self.import_interactor_request([("page", "2")])
        self.assertFalse(request.include_expired_plans)

    def test_that_submitted_form_without_basic_services_checkbox_excludes_basic_services(
        self,
    ) -> None:
        request = self.import_interactor_request([("search", ""), ("page", "2")])
        self.assertFalse(request.include_basic_services)

    def test_that_submitted_form_with_basic_services_checkbox_includes_basic_services(
        self,
    ) -> None:
        request = self.import_interactor_request(
            [("search", ""), ("include_basic_services", "y")]
        )
        self.assertTrue(request.include_basic_services)

    def test_that_submitted_form_with_expired_plans_checkbox_includes_expired_plans(
        self,
    ) -> None:
        request = self.import_interactor_request(
            [("search", ""), ("include_expired_plans", "y")]
        )
        self.assertTrue(request.include_expired_plans)


class FormTests(QueryOffersControllerTestCase):
    def test_that_default_form_has_default_values(self) -> None:
        form = self.import_form([])
        self.assertEqual(
            form,
            QueryOffersForm(
                search_value="",
                select_value="offer_name",
                radio_value="activation",
                include_expired_plans_value=False,
                include_basic_services_value=True,
            ),
        )

    def test_that_form_with_only_page_specified_has_default_values(self) -> None:
        form = self.import_form([("page", "2")])
        self.assertEqual(form, self.import_form([]))

    def test_that_submitted_values_are_shown_in_form(self) -> None:
        form = self.import_form(
            [
                ("search", " test "),
                ("select", "offer_id"),
                ("radio", "provider_name"),
                ("include_expired_plans", "y"),
            ]
        )
        self.assertEqual(
            form,
            QueryOffersForm(
                search_value=" test ",
                select_value="offer_id",
                radio_value="provider_name",
                include_expired_plans_value=True,
                include_basic_services_value=False,
            ),
        )

    def test_that_unknown_filter_and_sorting_are_shown_as_defaults_in_form(
        self,
    ) -> None:
        form = self.import_form([("select", "awqwrndaj"), ("radio", "sdfjk")])
        self.assertEqual(form.select_value, "offer_name")
        self.assertEqual(form.radio_value, "activation")


class PaginationTests(QueryOffersControllerTestCase):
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
