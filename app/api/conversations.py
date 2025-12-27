from fastapi import APIRouter, HTTPException, UploadFile, File, Depends
from schemas import (
    ConversationCreate,
    ConversationResponse,
    MessageCreate,
    DocumentResponse
)
from services import llm_service, document_service, conversation_service
from database import get_db_connection
from typing import List

router = APIRouter()
 
# ---------------- API TO CREATE CONVERSATION  ----------------
@router.post("/conversations", response_model=ConversationResponse)
def create_conversation_route(
    conversation: ConversationCreate,
    db=Depends(get_db_connection)
):
    # Retrieve relevant document chunks
    relevant_chunks = document_service.retrieve_relevant_chunks(
        conversation.first_message,
        db
    )
 
    # Generate LLM response
    assistant_response = llm_service.call_llm_with_rag(
        conversation.first_message,
        relevant_chunks
    )
 
    # Store conversation + messages
    return conversation_service.create_conversation(
        conversation.first_message,
        assistant_response,
        db
    )
 
# ---------------- API To RETRIEVE ALL CONVERSATION ----------------
@router.get("/conversations", response_model=List[ConversationResponse])
def get_all_conversations(db=Depends(get_db_connection)):
    return conversation_service.get_all_conversations(db)

# ---------------- API To GET CONVERSATION ACCORDING TO ID ----------------
@router.get("/conversations/{conversation_id}", response_model=ConversationResponse)
def get_conversation(conversation_id: int, db=Depends(get_db_connection)):
    conversation = conversation_service.get_conversation(conversation_id, db)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation
 
# ---------------- API TO DELETE CONVERSATION BY ID ----------------
@router.delete("/conversations/{conversation_id}")
def delete_conversation(conversation_id: int, db=Depends(get_db_connection)):
    deleted = conversation_service.delete_conversation(conversation_id, db)
    if not deleted:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"status": "deleted"}

# ---------------- API TO ADD NEW MESSAGE IN EXISTING CONVERSATION----------------
@router.post("/conversations/{conversation_id}/messages", response_model=ConversationResponse)
def add_message(
    conversation_id: int,
    message: MessageCreate,
    db=Depends(get_db_connection)
):
    return conversation_service.add_message(
        conversation_id,
        message.content,
        message.role,
        db
    ) 
 
# ---------------- API TO UPLOAD DOCUMENT ----------------
@router.post("/documents", response_model=DocumentResponse)
def upload_document(
    file: UploadFile = File(...),
    db=Depends(get_db_connection)
):
    return document_service.process_and_store(file, db)