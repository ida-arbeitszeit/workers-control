from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from uuid import UUID, uuid4

from tests.datetime_service import datetime_utc
from workers_control.core.interactors.get_plan_details import PlanDetails
from workers_control.core.interactors.query_companies import (
    CompanyFilter,
    CompanyQueryResponse,
    QueriedCompany,
    QueryCompaniesRequest,
)
from workers_control.core.interactors.query_offers import (
    OfferFilter,
    OfferQueryResponse,
    OfferSorting,
    QueriedOffer,
    QueryOffersRequest,
)


class QueriedOfferGenerator:
    def get_plan(
        self,
        plan_id: Optional[UUID] = None,
        company_id: Optional[UUID] = None,
        is_collaborating: bool = False,
        description: str = "For eating\nNext paragraph\rThird one",
        approval_date: Optional[datetime] = None,
        price_per_unit: Decimal = Decimal(5),
        is_expired: bool = False,
    ) -> QueriedOffer:
        if plan_id is None:
            plan_id = uuid4()
        if company_id is None:
            company_id = uuid4()
        if approval_date is None:
            approval_date = datetime.min
        return QueriedOffer(
            id=plan_id,
            name="Bread",
            description=description,
            provider_name="Planner name",
            provider_id=company_id,
            created_or_approved_on=approval_date,
            is_basic_service=False,
            price_per_unit=price_per_unit,
            is_public_service=False,
            is_collaborating=is_collaborating,
            is_expired=is_expired,
        )

    def get_basic_service(
        self,
        basic_service_id: Optional[UUID] = None,
        provider_id: Optional[UUID] = None,
        provider_name: str = "Provider name",
        name: str = "Tutoring",
        description: str = "BS description",
        created_on: Optional[datetime] = None,
    ) -> QueriedOffer:
        if basic_service_id is None:
            basic_service_id = uuid4()
        if provider_id is None:
            provider_id = uuid4()
        if created_on is None:
            created_on = datetime.min
        return QueriedOffer(
            id=basic_service_id,
            name=name,
            description=description,
            provider_name=provider_name,
            provider_id=provider_id,
            created_or_approved_on=created_on,
            is_basic_service=True,
        )

    def get_response(
        self,
        queried_plans: Optional[List[QueriedOffer]] = None,
        total_results: Optional[int] = None,
        query_string: Optional[str] = None,
        requested_offset: int = 0,
        requested_limit: Optional[int] = None,
        requested_filter_category: OfferFilter = OfferFilter.by_offer_name,
        requested_sorting_category: OfferSorting = OfferSorting.by_activation,
    ) -> OfferQueryResponse:
        if queried_plans is None:
            queried_plans = [self.get_plan() for _ in range(5)]
        if total_results is None:
            total_results = max(len(queried_plans), 100)
        return OfferQueryResponse(
            results=[plan for plan in queried_plans],
            total_results=total_results,
            request=QueryOffersRequest(
                offset=requested_offset,
                limit=requested_limit,
                query_string=query_string,
                filter_category=requested_filter_category,
                sorting_category=requested_sorting_category,
                include_expired_plans=False,
                include_basic_services=True,
            ),
        )


class QueriedCompanyGenerator:
    def get_company(
        self,
        name: Optional[str] = None,
        registered_on: Optional[datetime] = None,
    ) -> QueriedCompany:
        if name is None:
            name = "Some Company Name"
        if registered_on is None:
            registered_on = datetime_utc(2022, 1, 2)
        return QueriedCompany(
            company_id=uuid4(), company_name=name, registered_on=registered_on
        )

    def get_response(
        self,
        queried_companies: Optional[List[QueriedCompany]] = None,
        total_results: Optional[int] = None,
        query_string: Optional[str] = None,
        requested_offset: int = 0,
        requested_limit: Optional[int] = None,
        requested_filter_category: CompanyFilter = CompanyFilter.by_name,
    ) -> CompanyQueryResponse:
        if queried_companies is None:
            queried_companies = [self.get_company() for _ in range(5)]
        if total_results is None:
            total_results = max(len(queried_companies), 100)
        return CompanyQueryResponse(
            results=[company for company in queried_companies],
            total_results=total_results,
            request=QueryCompaniesRequest(
                offset=requested_offset,
                limit=requested_limit,
                query_string=query_string,
                filter_category=requested_filter_category,
            ),
        )


class PlanDetailsGenerator:
    def create_plan_details(
        self,
        plan_id: Optional[UUID] = None,
        is_active: bool = True,
        planner_id: Optional[UUID] = None,
        planner_name: str = "planner name",
        product_name: str = "product name",
        description: str = "test description",
        active_days: int = 5,
        timeframe: int = 7,
        production_unit: str = "Piece",
        amount: int = 100,
        means_cost: Decimal = Decimal(1),
        resources_cost: Decimal = Decimal(2),
        labour_cost: Decimal = Decimal(3),
        is_public_service: bool = False,
        labour_cost_per_unit: Decimal = Decimal(0.875),
        price_per_unit: Decimal = Decimal(0.061),
        is_collaborating: bool = False,
        collaboration: Optional[UUID] = None,
        creation_date: datetime = datetime_utc(2023, 5, 1),
        approval_date: Optional[datetime] = None,
        expiration_date: Optional[datetime] = None,
    ) -> PlanDetails:
        if plan_id is None:
            plan_id = uuid4()
        if planner_id is None:
            planner_id = uuid4()
        if is_collaborating is None:
            is_collaborating = False
        assert isinstance(collaboration, UUID) or (collaboration is None)
        return PlanDetails(
            plan_id=plan_id,
            is_active=is_active,
            planner_id=planner_id,
            planner_name=planner_name,
            product_name=product_name,
            description=description,
            active_days=active_days,
            timeframe=timeframe,
            production_unit=production_unit,
            amount=amount,
            means_cost=means_cost,
            resources_cost=resources_cost,
            labour_cost=labour_cost,
            is_public_service=is_public_service,
            price_per_unit=price_per_unit,
            cost_per_unit=labour_cost_per_unit,
            is_collaborating=is_collaborating,
            collaboration=collaboration,
            creation_date=creation_date,
            approval_date=approval_date,
            expiration_date=expiration_date,
        )
