from twilio.rest import Client
from app.config import get_settings


settings = get_settings()


class TwilioAdapter:
    def __init__(self) -> None:
        self.client = Client(settings.twilio_account_sid, settings.twilio_auth_token)

    def send_whatsapp(self, to_number: str, body: str) -> None:
        self.client.messages.create(
            from_=f"whatsapp:{settings.twilio_whatsapp_number.replace('whatsapp:', '')}",
            to=f"whatsapp:{to_number.replace('whatsapp:', '')}",
            body=body,
        )
