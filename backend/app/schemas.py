from datetime import datetime
from pydantic import BaseModel


class UploadKnowledgeRequest(BaseModel):
    title: str
    content: str


class UploadKnowledgeResponse(BaseModel):
    doc_id: int
    status: str


class ConversationSummary(BaseModel):
    id: int
    user_phone: str
    status: str
    updated_at: datetime


class MessageView(BaseModel):
    role: str
    body: str
    created_at: datetime


class ConversationDetail(BaseModel):
    id: int
    user_phone: str
    status: str
    messages: list[MessageView]
