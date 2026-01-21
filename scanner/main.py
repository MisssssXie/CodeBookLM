from fastapi import FastAPI
from contextlib import asynccontextmanager
from scanner.config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Check DB connection, git config
    print(f"Scanner starting up. Repo Storage: {settings.REPO_STORAGE_PATH}")
    yield
    # Shutdown
    print("Scanner shutting down")

app = FastAPI(lifespan=lifespan)

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from scanner.core.pipeline import Pipeline
from pydantic import BaseModel

class ScanRequest(BaseModel):
    url: str

@app.get("/")
def read_root():
    return {"status": "ok", "service": "CodeBookLM Scanner"}

@app.post("/scan")
def trigger_scan(request: ScanRequest):
    pipeline = Pipeline()
    # Run synchronously for MVP (should be background task in Prod)
    try:
        data = pipeline.run(request.url)
        return {"status": "success", "modules_count": len(data), "data": data}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/webhook")
def handle_webhook(payload: dict):
    # TODO: Parse Gitea payload to get repo URL
    return {"status": "received"}

if __name__ == "__main__":
    import uvicorn
    # Reload=True for dev
    uvicorn.run("scanner.main:app", host="0.0.0.0", port=8000, reload=True)
