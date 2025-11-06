from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
from api.routes import router

load_dotenv()

app = FastAPI(
    title="AI Product Lifecycle Engine",
    description="Generate workflows, PRDs, code, tests, and traceability matrices from use case requirements",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api", tags=["api"])

@app.get("/")
async def root():
    return {"message": "AI Product Lifecycle Engine API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
