# 📄 Detector de Páginas Duplicadas en PDF - Web Edition

Versión web profesional del [Detector de Páginas Duplicadas en PDF](https://github.com/jmcstoltze/DetectorDuplicadosPDF), construida con Django REST Framework + React + Docker.

## 🚀 ¿En qué consiste?

Esta aplicación web eleva el script original a una plataforma profesional, permitiendo:

- Subir PDFs escaneados a través de una interfaz web moderna
- Detectar automáticamente páginas duplicadas usando hashing perceptual
- Ver resultados detallados con páginas a conservar y eliminar
- Historial de análisis con caché por hash SHA-256
- Arquitectura dockerizada con Django + React + PostgreSQL

## 🐳 Levantar el proyecto con Docker

### Requisitos previos

- Docker
- Docker Compose

### Variables de entorno

Se debe crear un archivo .env en la raíz del proyecto:

```bash
DB_NAME=pdfdetector
DB_USER=pdfuser
DB_PASSWORD=pdfpass123
DB_HOST=db
DB_PORT=5432

DJANGO_SECRET_KEY=tu-secret-key-aqui
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,backend

REACT_APP_API_URL=http://localhost:8000/api

POSTGRES_DB=pdfdetector
POSTGRES_USER=pdfuser
POSTGRES_PASSWORD=pdfpass123
```

💡 Nota: El repositorio incluye un archivo .env.example como plantilla. Cópialo y ajústalo según necesites.

### Comandos

```bash
# Clonar el repositorio
git clone git@github.com:jmcstoltze/DetectorDuplicadosPDF_WebEdition.git

# Construir y levantar los contenedores
docker compose up --build -d

# Crear el superusuario para el backend
docker compose exec backend python manage.py createsuperuser
```

## 🌐 Acceder a la aplicación

🖥️ Frontend: http://localhost:3000

🔧 Admin Django: http://localhost:8000/admin/
