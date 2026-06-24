# Use official lightweight Python image
FROM python:3.9-slim

# Set working directory inside the container
WORKDIR /app

# Install system dependencies needed for FAISS and other packages
RUN apt-get update && apt-get install -y \
    build-essential \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements file first to leverage Docker cache
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Pre-download the sentence-transformers model during BUILD so it's cached in the image
# This avoids a slow download at runtime startup
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

# Copy the rest of the application files
COPY . .

# Expose the port Flask runs on (Hugging Face Spaces uses port 7860 by default)
EXPOSE 7860

# Set PORT environment variable explicitly for Hugging Face
ENV PORT=7860

# Command to run the application (host set to 0.0.0.0, port set to 7860)
CMD ["python", "server.py"]
