from fastapi import FastAPI
from api import conversations

app = FastAPI()

# Include the conversations router
app.include_router(conversations.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the RAG PDF Chatbot API!"}