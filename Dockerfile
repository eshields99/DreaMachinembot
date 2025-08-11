# Use Python 3.11 runtime as base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy Python requirements and install dependencies
COPY pyproject.toml ./
RUN pip install -e .

# Copy application code
COPY main.py deploy.py ./
COPY static/ ./static/
COPY templates/ ./templates/

# Create required directories if they don't exist
RUN mkdir -p static templates

# Expose port 5000 for the application
EXPOSE 5000

# Set environment variable for port
ENV PORT=5000

# Run the deployment entry point
CMD ["python", "deploy.py"]