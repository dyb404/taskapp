FROM python:3.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends chromium chromium-driver \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /tests
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY test_app.py .
RUN mkdir -p /tests/reports
CMD ["pytest", "test_app.py", "-v", "--junitxml=/tests/reports/report.xml"]
