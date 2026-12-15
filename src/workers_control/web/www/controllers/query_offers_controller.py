from dataclasses import dataclass

from workers_control.core.interactors.query_offers import (
    OfferFilter,
    OfferSorting,
    QueryOffersRequest,
)
from workers_control.web.forms import QueryOffersForm
from workers_control.web.pagination import DEFAULT_PAGE_SIZE, calculate_current_offset
from workers_control.web.request import QueryString, Request

FORM_FIELD_NAMES = [
    "search",
    "select",
    "radio",
    "include_expired_plans",
    "include_basic_services",
]


@dataclass
class QueryOffersController:
    def import_form_data(
        self, request: Request
    ) -> tuple[QueryOffersForm, QueryOffersRequest]:
        form = self._import_form(request.query_string())
        interactor_request = QueryOffersRequest(
            query_string=form.search_value.strip() or None,
            filter_category=(
                OfferFilter.by_offer_id
                if form.select_value == "offer_id"
                else OfferFilter.by_offer_name
            ),
            sorting_category=(
                OfferSorting.by_provider_name
                if form.radio_value == "provider_name"
                else OfferSorting.by_activation
            ),
            include_expired_plans=form.include_expired_plans_value,
            include_basic_services=form.include_basic_services_value,
            offset=calculate_current_offset(request=request, limit=DEFAULT_PAGE_SIZE),
            limit=DEFAULT_PAGE_SIZE,
        )
        return form, interactor_request

    def _import_form(self, query_string: QueryString) -> QueryOffersForm:
        if not any(query_string.get(name) for name in FORM_FIELD_NAMES):
            return QueryOffersForm(
                search_value="",
                select_value="offer_name",
                radio_value="activation",
                include_expired_plans_value=False,
                include_basic_services_value=True,
            )
        return QueryOffersForm(
            search_value=query_string.get_last_value("search") or "",
            select_value=(
                "offer_id"
                if query_string.get_last_value("select") == "offer_id"
                else "offer_name"
            ),
            radio_value=(
                "provider_name"
                if query_string.get_last_value("radio") == "provider_name"
                else "activation"
            ),
            include_expired_plans_value=bool(query_string.get("include_expired_plans")),
            include_basic_services_value=bool(
                query_string.get("include_basic_services")
            ),
        )
