from fastapi import FastAPI;

app = FastAPI (
    title = "Smart Ops Agent API",
    description = "Smart Ops Agent Backend",
    version = "0.1.0",
)

@app.get("/api/health")
def health_check() -> dict[str,str]:
    return {
        "status": "OK",
        "service": "smart-ops-agent",
    }