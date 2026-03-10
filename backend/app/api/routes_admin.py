import uuid
from fastapi import APIRouter, Depends, HTTPException, File, Form, UploadFile
from sqlalchemy.orm import Session
from app.db import get_db
from app.dependencies import get_llm_client, get_vector_store
from app.domain.interfaces import LLMClient, VectorStoreClient
from app.domain.use_cases import chunk_text
from app.models import Conversation, KnowledgeChunk, KnowledgeDocument, Message, User
from app.schemas import ConversationDetail, ConversationSummary, MessageView, UploadKnowledgeRequest, UploadKnowledgeResponse

router = APIRouter(prefix='/admin', tags=['admin'])


@router.post('/knowledge/upload')
async def upload_knowledge(
    title: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    llm: LLMClient = Depends(get_llm_client),
    vector_store: VectorStoreClient = Depends(get_vector_store),
) -> dict:
    content = await file.read()
    try:
        text_content = content.decode('utf-8')
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="Only UTF-8 encoded text files are supported.")

    doc = KnowledgeDocument(title=title, content=text_content, status='processing')
    db.add(doc)
    db.flush()

    chunks = chunk_text(doc.content)
    for idx, text in enumerate(chunks):
        vector = llm.embed(text)
        vector_id = str(uuid.uuid4())
        vector_store.upsert_chunk(
            vector_id=vector_id,
            vector=vector,
            payload={'doc_id': doc.id, 'chunk_index': idx, 'text': text, 'source': doc.title},
        )
        db.add(KnowledgeChunk(doc_id=doc.id, chunk_index=idx, text=text, vector_id=vector_id))

    doc.status = 'indexed'
    db.commit()
    return {'status': 'indexed', 'doc_id': doc.id, 'chunks': len(chunks)}


@router.get('/conversations', response_model=list[ConversationSummary])
def list_conversations(db: Session = Depends(get_db)) -> list[ConversationSummary]:
    rows = (
        db.query(Conversation, User)
        .join(User, User.id == Conversation.user_id)
        .order_by(Conversation.updated_at.desc())
        .limit(100)
        .all()
    )
    return [
        ConversationSummary(
            id=conv.id,
            user_phone=user.phone_number,
            status=conv.status,
            updated_at=conv.updated_at,
        )
        for conv, user in rows
    ]


@router.get('/conversations/{conversation_id}', response_model=ConversationDetail)
def get_conversation(conversation_id: int, db: Session = Depends(get_db)) -> ConversationDetail:
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).one_or_none()
    if not conv:
        raise HTTPException(status_code=404, detail='conversation not found')

    user = db.query(User).filter(User.id == conv.user_id).one()
    msgs = (
        db.query(Message)
        .filter(Message.conversation_id == conv.id)
        .order_by(Message.id.asc())
        .all()
    )
    return ConversationDetail(
        id=conv.id,
        user_phone=user.phone_number,
        status=conv.status,
        messages=[MessageView(role=m.role, body=m.body, created_at=m.created_at) for m in msgs],
    )
