# RAG PDF Chatbot
This folder contains the implementation for a chatbot using Retrieval-Augmented Generation (RAG) with PDF support.

## Features
- Grounded Chat Mode: Users can chat with the LLM using context retrieved from uploaded PDFs.
- Document upload and chunking for context retrieval.
- Conversation history management.
- Integration with external LLM APIs.

## Folder Structure
- `app/`: Contains the backend application code.
- `tests/`: Contains unit tests results for the application.
- `build/`: Contains script for generating docker image
- `run/`: Contains script for generating docker container from image
- `Dockerfile`: Docker configuration for containerization.
- `requirements.txt`: Python dependencies.

## Getting Started
1. First create the docker image by running script inside build folder: `./build/build.sh`
2. Then run docker image by running script inside run folder: `./run/run.sh`
3. After that container will get up, now send request using CURL or Postman 