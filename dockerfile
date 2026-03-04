# Dockerfile
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install deps
RUN pip install --no-cache-dir flask

# Copy app
COPY app.py /app/app.py

# Keep DB in a writable, optionally mountable location
VOLUME ["/data"]
ENV DB_PATH=/data/course_checklist.db

# Expose the port the app listens on
EXPOSE 5010

# Run
CMD ["python", "/app/app.py"]
