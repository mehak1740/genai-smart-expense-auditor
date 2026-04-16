FROM python:3.11-slim

# Prevent Python from writing .pyc files and enable unbuffered logging
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Install system dependencies for OpenCV, OCR, and other libraries
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Pre-download EasyOCR models to avoid cold-start delays
RUN python -c "import easyocr; reader = easyocr.Reader(['en'])"

# Copy the rest of the application
COPY . .

# Create the database if it doesn't exist (initial seed)
RUN python setup_db.py

# Expose ports
# Cloud Run typically uses 8080, which we will use for Streamlit
EXPOSE 8080
# API will run on 8001 internally
EXPOSE 8001

# Make start script executable
RUN chmod +x start.sh

# Start the system
CMD ["./start.sh"]
