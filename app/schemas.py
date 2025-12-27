from pydantic import BaseModel
from datetime import datetime
from typing import List

class ConversationCreate(BaseModel):
    first_message: str

class MessageResponse(BaseModel):
    content: str
    role: str
    timestamp: datetime

    class Config:
        orm_mode = True

class ConversationResponse(BaseModel):
    id: int
    created_at: datetime
    messages: List[MessageResponse]

    class Config:
        orm_mode = True

class MessageCreate(BaseModel):
    content: str
    role: str

class DocumentResponse(BaseModel):
    id: int
    name: str
    uploaded_at: datetime

    class Config:
        orm_mode = True

