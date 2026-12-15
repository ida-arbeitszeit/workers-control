from typing import Optional

from tests.base_test_case import BaseTestCase
from tests.datetime_service import datetime_utc
from workers_control.core.interactors.query_companies import (
    CompanyFilter,
    CompanyQueryResponse,
    QueryCompaniesInteractor,
    QueryCompaniesRequest,
)
from workers_control.core.records import Company


class TestQueryCompanies(BaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.interactor = self.injector.get(QueryCompaniesInteractor)

    def company_in_results(
        self, company: Company, response: CompanyQueryResponse
    ) -> bool:
        return any((result.company_id == company.id for result in response.results))

    def test_that_no_company_is_returned_when_searching_an_empty_repository(
        self,
    ) -> None:
        response = self.interactor.execute(make_request(None, CompanyFilter.by_name))
        assert not response.results
        response = self.interactor.execute(make_request(None, CompanyFilter.by_email))
        assert not response.results

    def test_that_company_is_returned_when_searching_without_query(self) -> None:
        expected_company = self.company_generator.create_company_record(
            name="My Company"
        )
        response = self.interactor.execute(make_request(None, CompanyFilter.by_name))
        assert self.company_in_results(expected_company, response)

    def test_that_company_is_returned_when_searching_with_empty_query_string(
        self,
    ) -> None:
        expected_company = self.company_generator.create_company_record(
            name="My Company"
        )
        response = self.interactor.execute(make_request("", CompanyFilter.by_name))
        assert self.company_in_results(expected_company, response)

    def test_that_companies_where_name_is_exact_match_are_returned(self) -> None:
        expected_company = self.company_generator.create_company_record(
            name="My Company"
        )
        response = self.interactor.execute(
            make_request("My Company", CompanyFilter.by_name)
        )
        assert self.company_in_results(expected_company, response)

    def test_query_substring_of_name_returns_correct_result(self) -> None:
        expected_company = self.company_generator.create_company_record(
            name="My Company"
        )
        response = self.interactor.execute(
            make_request("Company", CompanyFilter.by_name)
        )
        assert self.company_in_results(expected_company, response)

    def test_that_companies_where_name_not_match_are_not_returned(self) -> None:
        self.company_generator.create_company_record(name="My Company")
        response = self.interactor.execute(
            make_request("Factory", CompanyFilter.by_name)
        )
        assert not response.results

    def test_that_capitalization_is_ignored_in_name(self) -> None:
        expected_company = self.company_generator.create_company_record(
            name="My Company"
        )
        response = self.interactor.execute(
            make_request("company", CompanyFilter.by_name)
        )
        assert self.company_in_results(expected_company, response)

    def test_that_companies_where_email_is_exact_match_are_returned(self) -> None:
        expected_company = self.company_generator.create_company_record(
            email="company@provider.de"
        )
        response = self.interactor.execute(
            make_request("company@provider.de", CompanyFilter.by_email)
        )
        assert self.company_in_results(expected_company, response)

    def test_query_substring_of_email_returns_correct_result(self) -> None:
        expected_company = self.company_generator.create_company_record(
            email="company@provider.de"
        )
        response = self.interactor.execute(
            make_request("company", CompanyFilter.by_email)
        )
        assert self.company_in_results(expected_company, response)

    def test_that_companies_where_email_not_match_are_not_returned(self) -> None:
        self.company_generator.create_company_record(email="company@provider.de")
        response = self.interactor.execute(
            make_request("factory", CompanyFilter.by_email)
        )
        assert not response.results

    def test_that_capitalization_is_ignored_in_email(self) -> None:
        expected_company = self.company_generator.create_company_record(
            email="company@provider.de"
        )
        response = self.interactor.execute(
            make_request("Company", CompanyFilter.by_email)
        )
        assert self.company_in_results(expected_company, response)

    def test_that_registration_date_of_company_is_returned(self) -> None:
        expected_registration_date = datetime_utc(2022, 1, 25)
        self.datetime_service.freeze_time(expected_registration_date)
        self.company_generator.create_company()
        self.datetime_service.freeze_time(datetime_utc(2022, 1, 26))
        response = self.interactor.execute(make_request())
        assert response.results[0].registered_on == expected_registration_date


class TestPagination(BaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.query_companies = self.injector.get(QueryCompaniesInteractor)

    def test_that_total_results_is_1_if_one_company_exists(
        self,
    ) -> None:
        self.company_generator.create_company()
        response = self.query_companies.execute(make_request())
        self.assertEqual(response.total_results, 1)

    def test_that_total_results_is_6_if_six_companies_are_present(
        self,
    ) -> None:
        for _ in range(6):
            self.company_generator.create_company()
        response = self.query_companies.execute(make_request())
        assert response.total_results == 6

    def test_that_first_10_companies_are_returned_if_limit_is_10(
        self,
    ) -> None:
        for _ in range(20):
            self.company_generator.create_company()
        response = self.query_companies.execute(make_request(limit=10))
        assert len(response.results) == 10

    def test_that_all_companies_are_returned_if_limit_is_0_and_there_are_20_companies(
        self,
    ) -> None:
        for _ in range(20):
            self.company_generator.create_company()
        response = self.query_companies.execute(make_request())
        assert len(response.results) == 20

    def test_that_5_companies_are_returned_on_second_page_if_20_companies_exist_and_offset_is_15(
        self,
    ) -> None:
        for _ in range(20):
            self.company_generator.create_company()
        response = self.query_companies.execute(make_request(offset=15))
        assert len(response.results) == 5


def make_request(
    query: Optional[str] = None,
    category: Optional[CompanyFilter] = None,
    offset: Optional[int] = None,
    limit: Optional[int] = None,
) -> QueryCompaniesRequest:
    return QueryCompaniesRequest(
        query_string=query or "",
        filter_category=category or CompanyFilter.by_name,
        offset=offset,
        limit=limit,
    )
