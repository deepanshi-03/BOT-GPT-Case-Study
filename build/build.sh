#!/bin/bash

# Step 1: Navigate to the project directory
cd /home/amantya/Desktop/rag_pdf_chatbot

# Step 2: Build the Docker image
echo "Building the Docker image for RAG chatbot..."
sudo docker build -t rag-chatbot .

# Step 3: Confirm the build is complete
echo "Docker image for RAG chatbot built successfully!"
