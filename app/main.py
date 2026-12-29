from fastapi import FastAPI, HTTPException
from app.services.provider import get_provider, ProviderUnavailableError,ProviderRequestError,InputBudgetExceededError
from app.schemas.chat import ChatRequest
from fastapi.responses import FileResponse
from pathlib import Path



app = FastAPI(
    title="ENOS.AI",
    version="0.1.0"
)

provider = get_provider()

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "ENOS.AI"
    }
    
@app.get("/")
def home():
    return FileResponse(
        Path(__file__).resolve().parent / "static" / "index.html"
    )
    
@app.post("/chat")
def chat(request: ChatRequest):

    try:
        response = provider.generate(
            prompt=request.prompt,
            history=request.history
        )
        return {"response": response}

    except ProviderUnavailableError:
        raise HTTPException(
            status_code=503,
            detail="LLM provider is temporarily unavailable"
        )

    except ProviderRequestError:
        raise HTTPException(
            status_code=502,
            detail="LLM provider request failed"
        )
        
    except InputBudgetExceededError:
        raise HTTPException(
            status_code=413,
            detail="Input token budget exceeded"
        )