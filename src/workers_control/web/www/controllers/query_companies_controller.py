from dataclasses import dataclass

from workers_control.core.interactors.query_companies import (
    CompanyFilter,
    QueryCompaniesRequest,
)
from workers_control.web.forms import QueryCompaniesForm
from workers_control.web.pagination import DEFAULT_PAGE_SIZE, calculate_current_offset
from workers_control.web.request import Request


@dataclass
class QueryCompaniesController:
    def import_form_data(
        self, request: Request
    ) -> tuple[QueryCompaniesForm, QueryCompaniesRequest]:
        query_string = request.query_string()
        form = QueryCompaniesForm(
            search_value=query_string.get_last_value("search") or "",
            select_value=(
                "Email" if query_string.get_last_value("select") == "Email" else "Name"
            ),
        )
        interactor_request = QueryCompaniesRequest(
            query_string=form.search_value.strip() or None,
            filter_category=(
                CompanyFilter.by_email
                if form.select_value == "Email"
                else CompanyFilter.by_name
            ),
            offset=calculate_current_offset(request=request, limit=DEFAULT_PAGE_SIZE),
            limit=DEFAULT_PAGE_SIZE,
        )
        return form, interactor_request
