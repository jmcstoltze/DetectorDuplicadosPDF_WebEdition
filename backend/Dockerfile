FROM python:3.11-slim

WORKDIR /app

# Instalar dependencias del sistema para PyMuPDF
RUN apt-get update && apt-get install -y \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Crear directorio para archivos media
RUN mkdir -p media staticfiles

# Exponer puerto
EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]