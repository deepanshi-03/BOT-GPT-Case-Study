from PyPDF2 import PdfReader
import logging
from datetime import datetime
from typing import List
from database import get_db_connection
import re
from transformers import pipeline, AutoTokenizer
 
class LLMService:
    def __init__(self):
        self.tokenizer = AutoTokenizer.from_pretrained("gpt2")
        self.tokenizer.pad_token = self.tokenizer.eos_token
 
        self.generator = pipeline(
            "text-generation",
            model="gpt2",
            tokenizer=self.tokenizer,
            device=-1
        )
 
    def call_llm_with_rag(self, question: str, chunks: List[str]) -> str:
        # -------- HARD LIMITS (CRITICAL) --------
        MAX_CONTEXT_TOKENS = 600   # safe for GPT-2
        MAX_NEW_TOKENS = 150
 
        # Combine chunks
        context_text = "\n".join(chunks)
 
        # Tokenize & trim context
        context_tokens = self.tokenizer.encode(context_text)
        if len(context_tokens) > MAX_CONTEXT_TOKENS:
            context_tokens = context_tokens[:MAX_CONTEXT_TOKENS]
            context_text = self.tokenizer.decode(context_tokens)
 
        prompt = (
            "You are a knowledgeable assistant.\n"
            "Answer clearly using ONLY the context.\n"
            "Do not repeat the question.\n\n"
            f"Context:\n{context_text}\n\n"
            f"Question:\n{question}\n\n"
            "Answer:\n"
        )
 
        result = self.generator(
            prompt,
            max_new_tokens=MAX_NEW_TOKENS,
            temperature=0.3,
            top_p=0.85,
            repetition_penalty=1.3,
            do_sample=True,
            pad_token_id=self.tokenizer.eos_token_id
        )
 
        generated = result[0]["generated_text"]
        answer = generated.replace(prompt, "").strip()
 
        # Remove repetition
        lines = []
        for line in answer.splitlines():
            line = line.strip()
            if line and line not in lines:
                lines.append(line)
 
        answer = " ".join(lines)
        answer = re.sub(r"\s+", " ", answer).strip()
 
        if len(answer) < 10:
            return "I could not find a clear answer from the documents."
 
        return answer

class ConversationService:
     
    def create_conversation(self, first_message: str, response: str, db):
        cursor = db.cursor()
 
        # Insert conversation
        cursor.execute(
            "INSERT INTO conversations (created_at) VALUES (%s) RETURNING id",
            (datetime.utcnow(),)
        )
        conversation_id = cursor.fetchone()["id"]
 
        # Insert user message
        cursor.execute(
            """
            INSERT INTO messages (conversation_id, content, role, timestamp)
            VALUES (%s, %s, %s, %s)
            """,
            (conversation_id, first_message, "user", datetime.utcnow())
        )
 
        # Insert assistant message
        cursor.execute(
            """
            INSERT INTO messages (conversation_id, content, role, timestamp)
            VALUES (%s, %s, %s, %s)
            """,
            (conversation_id, response, "assistant", datetime.utcnow())
        )
 
        db.commit()
        cursor.close()
 
        return self.get_conversation(conversation_id, db)
    
    def get_all_conversations(self, db):
        cursor = db.cursor()
 
        # Fetch conversations
        cursor.execute(
            "SELECT id, created_at FROM conversations ORDER BY created_at DESC"
        )
        conversations = cursor.fetchall()
    
        result = []
    
        for conv in conversations:
            cursor.execute(
                """
                SELECT content, role, timestamp
                FROM messages
                WHERE conversation_id = %s
                ORDER BY timestamp
                """,
                (conv["id"],)
            )
            messages = cursor.fetchall()
    
            result.append({
                "id": conv["id"],
                "created_at": conv["created_at"],
                "messages": messages
            })
    
        cursor.close()
        return result
    
 
    def get_conversation(self, conversation_id: int, db):
        cursor = db.cursor()
 
        cursor.execute(
            "SELECT id, created_at FROM conversations WHERE id=%s",
            (conversation_id,)
        )
        conversation = cursor.fetchone()
        if not conversation:
            return None
 
        cursor.execute(
            """
            SELECT content, role, timestamp
            FROM messages
            WHERE conversation_id=%s
            ORDER BY timestamp
            """,
            (conversation_id,)
        )
        messages = cursor.fetchall()
        cursor.close()
        return {
            "id": conversation["id"],
            "created_at": conversation["created_at"],
            "messages": messages
        }
    
    def add_message(self, conversation_id: int, content: str, role: str, db):
        cursor = db.cursor()
 
        cursor.execute(
            """
            INSERT INTO messages (conversation_id, content, role, timestamp)
            VALUES (%s, %s, %s, %s)
            """,
            (conversation_id, content, role, datetime.utcnow())
        )
        db.commit()
        cursor.close()
 
        return self.get_conversation(conversation_id, db)
 
    def delete_conversation(self, conversation_id: int, db):
        cursor = db.cursor()
 
        cursor.execute(
            "DELETE FROM conversations WHERE id=%s RETURNING id",
            (conversation_id,)
        )
        deleted = cursor.fetchone()
        db.commit()
        cursor.close()
 
        return bool(deleted)

class DocumentService:
    def process_and_store(self, file, db):
        try:
            reader = PdfReader(file.file)
 
            chunks = []
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    chunks.extend(text.split("\n\n"))
 
            cursor = db.cursor()
 
            cursor.execute(
                "INSERT INTO documents (name, uploaded_at) VALUES (%s, %s) RETURNING id",
                (file.filename, datetime.utcnow())
            )
            document_id = cursor.fetchone()["id"]
 
            for chunk in chunks:
                cursor.execute(
                    "INSERT INTO document_chunks (document_id, content) VALUES (%s, %s)",
                    (document_id, chunk)
                )
 
            db.commit()
            cursor.close()
 
            return {
                "id": document_id,
                "name": file.filename,
                "uploaded_at": datetime.utcnow()
            }
 
        except Exception as e:
            logging.error(f"Failed to process PDF: {e}")
            raise ValueError("Invalid PDF file.")

    def retrieve_relevant_chunks(self, query: str, db) -> List[str]:
        cursor = db.cursor()
        cursor.execute(
            "SELECT content FROM document_chunks WHERE content ILIKE %s LIMIT 2",
            (f"%{query}%",)
        )
        data = cursor.fetchall()
        chunks = [row["content"] for row in data]
        cursor.close()
        print(f"Retrieved {len(chunks)} relevant chunks for query: {query}")
        return chunks

llm_service = LLMService()
conversation_service = ConversationService()
document_service = DocumentService()