from dataclasses import dataclass

from workers_control.core.datetime_service import DatetimeService
from workers_control.core.repositories import DatabaseGateway

from .interface import EmailPlugin


@dataclass
class MailStorageService(EmailPlugin):
    database_gateway: DatabaseGateway
    datetime_service: DatetimeService

    def send_message(
        self,
        subject: str,
        recipients: list[str],
        html: str,
        sender: str,
    ) -> None:
        now = self.datetime_service.now()
        for recipient in recipients:
            self.database_gateway.create_email(
                created_at=now,
                recipient=recipient,
                sender=sender,
                subject=subject,
                html=html,
            )
