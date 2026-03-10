from datetime import datetime
from celery import Celery
from sqlalchemy.orm import Session
from app.config import get_settings
from app.db import SessionLocal
from app.models import Conversation, InboundEvent, Message, User
from app.services.rag import generate_grounded_reply
from app.infra.twilio_client import TwilioAdapter
from app.dependencies import get_llm_client, get_vector_store
import logging

logger = logging.getLogger(__name__)

settings = get_settings()
celery_app = Celery('genai_bot', broker=settings.redis_url, backend=settings.redis_url)


def _get_or_create_conversation(db: Session, user_phone: str) -> Conversation:
    user = db.query(User).filter(User.phone_number == user_phone).one_or_none()
    if not user:
        user = User(phone_number=user_phone)
        db.add(user)
        db.flush()

    convo = (
        db.query(Conversation)
        .filter(Conversation.user_id == user.id, Conversation.status == 'active')
        .order_by(Conversation.id.desc())
        .first()
    )
    if convo:
        return convo

    convo = Conversation(user_id=user.id, status='active')
    db.add(convo)
    db.flush()
    return convo


@celery_app.task(name='process_inbound_event')
def process_inbound_event(event_id: int) -> None:
    db = SessionLocal()
    try:
        event = db.query(InboundEvent).filter(InboundEvent.id == event_id).one_or_none()
        if not event or event.processed:
            return

        conversation = _get_or_create_conversation(db, event.user_phone)
        db.add(Message(conversation_id=conversation.id, role='user', body=event.body))
        db.flush()

        if event.body.strip().lower() in {'bye', 'exit', 'quit'}:
            reply = 'Thanks for reaching out. A Honda executive can continue helping you anytime.'
            conversation.status = 'closed'
        else:
            llm = get_llm_client()
            vector_store = get_vector_store()
            reply = generate_grounded_reply(db, conversation.id, event.user_phone, event.body, llm, vector_store)

        db.add(Message(conversation_id=conversation.id, role='assistant', body=reply))
        conversation.updated_at = datetime.utcnow()
        event.processed = True
        db.commit()

        TwilioAdapter().send_whatsapp(to_number=event.user_phone, body=reply)
    except Exception as exc:
        logger.error('Failed to process inbound event %s: %s', event_id, exc, exc_info=True)
        db.rollback()
        raise
    finally:
        db.close()
