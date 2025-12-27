#!/bin/bash

# Step 1: Navigate to the project directory
cd /home/amantya/Desktop/rag_pdf_chatbot

# Step 2: Run the Docker container
echo "Running the Docker container for RAG chatbot..."

sudo docker run -d \
  --name rag-chatbot \
  -p 8006:8006 \
  rag-chatbot

# Step 3: Confirm the container is running
echo "RAG chatbot is now running at http://localhost:8006"

