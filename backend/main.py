# Lancement du serveur FastAPI
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.commerce import router as commerce_router

app = FastAPI(title="API Loca'Lyon", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(commerce_router)


@app.get("/")
def root():
    return {"message": "API Loca'Lyon opérationnelle"}