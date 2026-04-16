#!/bin/bash

# Start the FastAPI backend in the background
echo "Starting API Backend on port 8001..."
uvicorn app.api_server:app --host 0.0.0.0 --port 8001 &

# Wait for backend to be ready (optional but good for stability)
sleep 2

# Start the Streamlit frontend in the foreground
# Cloud Run expects the process to stay alive and listen on the port defined by $PORT (default 8080)
echo "Starting Streamlit UI on port ${PORT:-8080}..."
streamlit run app/streamlit_app.py --server.port ${PORT:-8080} --server.address 0.0.0.0
