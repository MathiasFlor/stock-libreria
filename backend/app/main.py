from fastapi import FastAPI

from app.core.config import settings

# Instancia principal de la aplicacion web
app = FastAPI(title=settings.APP_NAME, version="0.1.0")

# Decorador que registra una ruta HTTP GET
@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "environment": settings.ENVIRONMENT,
    }