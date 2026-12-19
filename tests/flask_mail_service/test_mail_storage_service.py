from tests.base_test_case import BaseTestCase
from workers_control.flask.mail_service.mail_storage_service import (
    MailStorageService,
)


class MailStorageServiceTests(BaseTestCase):
    def test_that_one_email_is_stored_for_each_recipient(self) -> None:
        service = MailStorageService(
            database_gateway=self.database_gateway,
            datetime_service=self.datetime_service,
        )
        service.send_message(
            subject="subject",
            recipients=["a@example.org", "b@example.org"],
            html="<p>body</p>",
            sender="from@example.org",
        )
        recipients = sorted(
            email.recipient for email in self.database_gateway.get_emails()
        )
        self.assertEqual(recipients, ["a@example.org", "b@example.org"])
