FROM python:3.11-slim

WORKDIR /app

# Создаем папки заранее
RUN mkdir -p /app/static /app/templates

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY wait-for-it.sh /wait-for-it.sh
RUN chmod +x /wait-for-it.sh

COPY . .
COPY ./static /app/static
COPY ./templates /app/templates


CMD ["./wait-for-it.sh", "db:5432", "--", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "5000"]