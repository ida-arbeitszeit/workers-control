from dataclasses import dataclass

from workers_control.core.interactors.show_inbound_collaboration_request import Response
from workers_control.web.translator import Translator
from workers_control.web.url_index import UrlIndex
from workers_control.web.www.navbar import NavbarItem


@dataclass
class ViewModel:
    collaboration_summary_url: str
    collaboration_name: str
    collaboration_id: str
    plan_details_url: str
    plan_product_name: str
    plan_id: str
    deny_collaboration_request_url: str
    accept_collaboration_request_url: str
    navbar_items: list[NavbarItem]


@dataclass
class ShowInboundCollaborationRequestPresenter:
    url_index: UrlIndex
    translator: Translator

    def present(self, response: Response) -> ViewModel:
        return ViewModel(
            collaboration_summary_url=self.url_index.get_collab_summary_url(
                collab_id=response.collaboration_id
            ),
            collaboration_name=response.collaboration_name,
            collaboration_id=str(response.collaboration_id),
            plan_details_url=self.url_index.get_plan_details_url(response.plan_id),
            plan_product_name=response.plan_product_name,
            plan_id=str(response.plan_id),
            deny_collaboration_request_url=self.url_index.get_deny_collaboration_request_url(),
            accept_collaboration_request_url=self.url_index.get_accept_collaboration_request_url(),
            navbar_items=[
                NavbarItem(
                    text=self.translator.gettext("My collaborations"),
                    url=self.url_index.get_my_collaborations_url(),
                ),
                NavbarItem(
                    text=self.translator.gettext("Incoming collaboration request"),
                    url=None,
                ),
            ],
        )
