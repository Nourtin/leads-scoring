# ---- Builder stage ----
FROM python:3.11-slim AS builder

WORKDIR /app

# Install build dependencies (if any) and dependencies
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# ---- Final stage ----
FROM python:3.11-slim

WORKDIR /app

# Copy installed packages from the builder stage
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application code
COPY . .

# Expose the ports used by the API and Streamlit
EXPOSE 8000 8501

# Default command (can be overridden by docker-compose)
CMD ["uvicorn", "backend:app", "--host", "0.0.0.0", "--port", "8000"]
