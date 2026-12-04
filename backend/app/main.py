from fastapi import FastAPI

app = FastAPI(
    title="AU SmartBank AI",
    description="Agentic Multilingual Banking RAG Assistant",
    version="1.0.0"
)

@app.get("/")
def root():
    return {
        "message": "AU SmartBank AI is running",
        "status": "success"
    }

@app.get("/api/health")
def health():
    return {"status": "healthy"}