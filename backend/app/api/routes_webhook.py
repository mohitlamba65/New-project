from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from twilio.request_validator import RequestValidator
from app.config import get_settings
from app.db import get_db
from app.models import InboundEvent
from app.tasks import process_inbound_event

router = APIRouter(prefix='/webhooks', tags=['webhooks'])
settings = get_settings()


def _validate_twilio(request: Request, form_data: dict) -> bool:
    if not settings.twilio_validate_signature:
        return True
    signature = request.headers.get('X-Twilio-Signature', '')
    validator = RequestValidator(settings.twilio_auth_token)
    url = str(request.url)
    return validator.validate(url, form_data, signature)


@router.post('/twilio/whatsapp')
async def inbound_whatsapp(request: Request, db: Session = Depends(get_db)) -> dict:
    form = await request.form()
    data = dict(form)

    if not _validate_twilio(request, data):
        raise HTTPException(status_code=403, detail='invalid twilio signature')

    message_sid = data.get('MessageSid')
    user_phone = data.get('From', '')
    body = data.get('Body', '')

    if not message_sid or not user_phone:
        raise HTTPException(status_code=400, detail='missing required fields')

    existing = db.query(InboundEvent).filter(InboundEvent.message_sid == message_sid).one_or_none()
    if existing:
        return {'status': 'duplicate', 'event_id': existing.id}

    event = InboundEvent(message_sid=message_sid, user_phone=user_phone, body=body)
    db.add(event)
    db.commit()
    db.refresh(event)

    process_inbound_event.delay(event.id)
    return {'status': 'accepted', 'event_id': event.id}
