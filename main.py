# ============================================================
#  main.py — FastAPI Backend (Auto-Ingest any NSE stock)
# ============================================================

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, List
import os

from rag_pipeline import StockRAGPipeline

app = FastAPI(title="📈 NSE India Stock AI — Auto Ingest", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

print("Initializing NSE RAG pipeline...")
rag = StockRAGPipeline()
print("Backend ready! ✅")


# ── Models ────────────────────────────────────────────────────

class IngestRequest(BaseModel):
    tickers: List[str] = [
        "RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS",
        "SBIN.NS", "BHARTIARTL.NS", "ITC.NS", "WIPRO.NS", "HCLTECH.NS"
    ]

class ChatRequest(BaseModel):
    question: str
    ticker: Optional[str] = None  # Clean ticker e.g. "RELIANCE"

class ChatResponse(BaseModel):
    answer: str
    sources: List[str]
    ticker: Optional[str]
    ingest_status: str   # tells frontend if data was auto-fetched


# ── Routes ────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {
        "status": "ok",
        "message": "NSE Stock AI running! Auto-ingest enabled 🚀",
        "total_chunks": rag.get_stock_count(),
        "stocks_in_db": rag.get_stocks_in_db()
    }


@app.post("/api/ingest")
def ingest_stocks(request: IngestRequest):
    """Manually bulk-load a list of NSE stocks into ChromaDB."""
    try:
        tickers = []
        for t in request.tickers[:20]:
            t = t.upper().strip()
            if not t.endswith(".NS") and not t.endswith(".BO"):
                t = t + ".NS"
            tickers.append(t)

        total = rag.ingest_stocks(tickers)
        return {
            "success": True,
            "message": f"✅ ChromaDB now has {total} total chunks",
            "tickers": tickers,
            "total_chunks": total
        }
    except Exception as e:
        import traceback; traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Ingest failed: {str(e)}")


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """
    Ask a question. The pipeline will:
    1. Auto-detect the ticker from question or use the provided ticker
    2. Auto-fetch from Yahoo Finance if not in ChromaDB
    3. Return the answer + which data was used
    """
    try:
        query = request.question
        if request.ticker:
            query = f"For {request.ticker.upper()} NSE stock: {request.question}"

        # Pass ticker_hint so auto-ingest knows what to fetch
        answer, sources, ingest_status = rag.ask(
            question=query,
            ticker_hint=request.ticker
        )

        return ChatResponse(
            answer=answer,
            sources=sources,
            ticker=request.ticker,
            ingest_status=ingest_status
        )
    except Exception as e:
        import traceback; traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")


@app.get("/api/stocks")
def list_stocks():
    """Returns all tickers currently stored in ChromaDB."""
    in_db = rag.get_stocks_in_db()
    return {
        "stocks": in_db,
        "count": len(in_db),
        "total_chunks": rag.get_stock_count()
    }


@app.post("/api/ingest-one")
def ingest_one(ticker: str):
    """
    Manually force-refresh a single stock.
    e.g. POST /api/ingest-one?ticker=ZOMATO
    """
    try:
        clean = ticker.upper().strip().replace(".NS", "").replace(".BO", "")
        # Force refresh
        rag._ingested_at.pop(clean, None)
        status = rag.auto_ingest_if_needed(clean)
        return {
            "success": True,
            "status": status,
            "total_chunks": rag.get_stock_count()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Serve frontend
if os.path.exists("static"):
    app.mount("/", StaticFiles(directory="static", html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
