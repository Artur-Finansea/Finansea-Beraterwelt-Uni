FROM python:3.13-slim@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7 AS base
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 FLASK_DEBUG=0

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && useradd --system --user-group finansea \
    && mkdir instance && chown finansea:finansea instance

COPY app.py auth.py customers.py meetings.py history.py scenarios.py ./
COPY documents.py document_form.py document_pdf.py ./
COPY insurance.py insurance_math.py insurance_pdf.py ./
COPY retirement/*.py ./retirement/
USER finansea
CMD ["sh", "-c", "flask --app app init-db && exec gunicorn --bind 0.0.0.0:8000 app:app"]

FROM base AS local-demo
COPY local_demo.py .

# Standardziel ohne Schnelllogin-Modul
FROM base AS regular
