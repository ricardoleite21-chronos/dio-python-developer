FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
RUN useradd --create-home --uid 10001 lab && mkdir -p /app/var && chown -R lab:lab /app/var
COPY dataops_lab dataops_lab
COPY imageops imageops
COPY retail_dashboard retail_dashboard
COPY manage.py .
USER lab
CMD ["python", "-m", "dataops_lab.cli", "demo", "--db", "/app/var/retailops.sqlite", "--out", "/app/var/evidence"]
