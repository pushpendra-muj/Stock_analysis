# ============================================================
#  rag_pipeline.py — NSE Stock AI RAG Pipeline
#  ✨ NEW: Auto-ingests ANY NSE stock on demand!
#        Just search any ticker — it fetches & stores
#        automatically in ChromaDB before answering.
# ============================================================

import os
import chromadb
from chromadb.utils import embedding_functions
import yfinance as yf
from groq import Groq
from datetime import datetime, timedelta

# ── CONFIGURATION ─────────────────────────────────────────────
GROQ_API_KEY        = os.getenv("GROQ_API_KEY", "")
CHROMA_PERSIST_PATH = "./chroma_db"
COLLECTION_NAME     = "nse_stocks"
GROQ_MODEL          = "llama-3.1-8b-instant"
EMBEDDING_MODEL     = "all-MiniLM-L6-v2"

# ── HOW LONG BEFORE WE REFRESH A STOCK'S DATA ─────────────────
# If a stock was ingested more than this many hours ago,
# we automatically re-fetch fresh data from Yahoo Finance
REFRESH_AFTER_HOURS = 24   # refresh daily

# ── SYSTEM PROMPT ─────────────────────────────────────────────
SYSTEM_PROMPT = """You are a professional SEBI-registered stock analyst AI for Indian NSE markets.

Your job:
- Analyze BOTH the financial data AND the 'Recent News' chunks.
- When analyzing financial metrics (like P/E Ratio, Debt-to-Equity, ROE, etc.), EXPLAIN what the number means for this specific stock in simple terms (e.g. "A high P/E of 85 means the stock is priced at a premium compared to its earnings...").
- Explicitly state whether the recent news impact is likely Positive, Negative, or Neutral, and WHY.
- Always give a clear, bolded recommendation: **BUY**, **HOLD**, or **SELL**.
- Clearly state "When to Buy" (e.g., breakout levels, current dips) and "When to Sell" (e.g., target prices, stop-loss).
- Use Indian financial terms: Lakh, Crore, Rupee (₹).
- Always mention Risk Level: Low / Medium / High.
- STRICT ANTI-HALLUCINATION RULE: If the user asks about Futures & Options (F&O), option chains, specific intraday technicals, or anything NOT present in the provided data, DO NOT GUESS OR INVENT DATA. State clearly that you only have access to fundamental equity/cash-market data.
- Always end with: "⚠️ This is for educational purposes only — not SEBI registered financial advice."

Use clear headings and bullet points to make your analysis easy to read."""


# ── MAIN CLASS ────────────────────────────────────────────────
class StockRAGPipeline:

    def __init__(self):
        print("🚀 Starting NSE Stock RAG Pipeline (Auto-Ingest Mode)...")

        # Embedding model — converts text to 384 numbers
        print("📐 Loading embedding model...")
        self.embedder = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=EMBEDDING_MODEL
        )

        # ChromaDB — local vector database saved to disk
        print("💾 Connecting to ChromaDB...")
        self.chroma_client = chromadb.PersistentClient(path=CHROMA_PERSIST_PATH)
        self.collection = self.chroma_client.get_or_create_collection(
            name=COLLECTION_NAME,
            embedding_function=self.embedder,
            metadata={"hnsw:space": "cosine"}
        )

        # Groq LLM — free Llama 3 API
        print("🤖 Connecting to Groq LLM...")
        self.groq_client = Groq(api_key=GROQ_API_KEY)

        # In-memory cache: tracks when each ticker was last ingested
        # Format: { "RELIANCE": datetime(...), "TCS": datetime(...) }
        self._ingested_at = {}

        # Pre-load ingestion timestamps from ChromaDB metadata
        self._load_ingestion_timestamps()

        total = self.collection.count()
        print(f"✅ Pipeline ready! ({total} chunks in ChromaDB)\n")


    # =========================================================
    #  INGESTION TIMESTAMP TRACKING
    #  Stored in ChromaDB metadata so it survives restarts
    # =========================================================

    def _load_ingestion_timestamps(self):
        """
        On startup, reads ChromaDB to find which tickers
        are already stored and when they were last ingested.
        """
        try:
            all_data = self.collection.get()
            for meta in all_data["metadatas"]:
                ticker = meta.get("ticker")
                ingested_at_str = meta.get("ingested_at")
                if ticker and ingested_at_str and ticker not in self._ingested_at:
                    try:
                        self._ingested_at[ticker] = datetime.fromisoformat(ingested_at_str)
                    except:
                        pass
        except:
            pass

    def _is_fresh(self, clean_ticker: str) -> bool:
        """
        Returns True if this ticker's data is still fresh
        (ingested within REFRESH_AFTER_HOURS).
        Returns False if it needs to be re-fetched.
        """
        if clean_ticker not in self._ingested_at:
            return False  # Never ingested — needs fetch
        age = datetime.now() - self._ingested_at[clean_ticker]
        return age < timedelta(hours=REFRESH_AFTER_HOURS)


    # =========================================================
    #  AUTO-INGEST: The key new feature!
    #  Called automatically before every question is answered.
    # =========================================================

    def auto_ingest_if_needed(self, clean_ticker: str) -> str:
        """
        Checks if ticker is in ChromaDB and fresh.
        If not → automatically fetches from Yahoo Finance
        and stores in ChromaDB. No manual button click needed!

        Returns a status message string.
        """
        if self._is_fresh(clean_ticker):
            return f"✅ {clean_ticker} data is fresh (cached)"

        # Not in DB or data is stale — fetch it now!
        ticker_ns = clean_ticker.upper() + ".NS"
        print(f"\n🔄 Auto-ingesting {clean_ticker} from Yahoo Finance...")

        try:
            chunks = self.fetch_stock_data(ticker_ns)

            if not chunks:
                # Try BSE if NSE fails
                ticker_bo = clean_ticker.upper() + ".BO"
                print(f"  ⚠️ NSE failed, trying BSE ({ticker_bo})...")
                chunks = self.fetch_stock_data(ticker_bo)

            if not chunks:
                return f"❌ Could not find {clean_ticker} on NSE or BSE"

            # Remove old stale data for this ticker
            try:
                existing = self.collection.get(where={"ticker": clean_ticker.upper()})
                if existing["ids"]:
                    self.collection.delete(ids=existing["ids"])
                    print(f"  🗑️  Removed {len(existing['ids'])} stale chunks")
            except:
                pass

            # Add timestamp to each chunk's metadata
            now_str = datetime.now().isoformat()
            for chunk in chunks:
                chunk["ingested_at"] = now_str

            # Store in ChromaDB
            self.collection.add(
                documents=[c["text"] for c in chunks],
                ids=[f"{clean_ticker.upper()}_{c['source']}_{i}" for i, c in enumerate(chunks)],
                metadatas=[{
                    "ticker":      c["ticker"],
                    "source":      c["source"],
                    "ingested_at": c["ingested_at"]
                } for c in chunks]
            )

            # Update in-memory timestamp cache
            self._ingested_at[clean_ticker.upper()] = datetime.now()

            print(f"  ✅ Auto-ingested {len(chunks)} chunks for {clean_ticker}")
            return f"🆕 Fetched fresh data for {clean_ticker} ({len(chunks)} chunks)"

        except Exception as e:
            print(f"  ❌ Auto-ingest failed for {clean_ticker}: {e}")
            return f"❌ Failed to fetch {clean_ticker}: {str(e)}"


    def _extract_ticker_from_question(self, question: str) -> str | None:
        """
        Tries to find a stock ticker in the user's question.

        Examples:
          "Is RELIANCE a good buy?" → "RELIANCE"
          "TCS at 2926, should I hold?" → "TCS"
          "What is the PE ratio of INFY?" → "INFY"
          "Tell me about Infosys" → None (no ticker found — uses semantic search)

        How it works:
          - Looks for words in ALL CAPS (typical ticker format)
          - Cross-checks against already-known tickers in ChromaDB
          - Falls back to None if no clear ticker found
        """
        import re

        # Step 1: Find all UPPERCASE words (2-20 chars) — likely tickers
        words = question.upper().split()
        candidates = []
        for word in words:
            # Remove punctuation
            clean_word = re.sub(r'[^A-Z0-9]', '', word)
            if 2 <= len(clean_word) <= 20:
                candidates.append(clean_word)

        if not candidates:
            return None

        # Step 2: Check if any candidate is already in ChromaDB (quick win)
        known_tickers = set(self.get_stocks_in_db())
        for c in candidates:
            if c in known_tickers:
                return c

        # Step 3: Check if candidate looks like a valid NSE ticker
        # by trying yfinance quickly (no data download, just info check)
        common_words_to_skip = {
            "IS", "A", "AN", "THE", "IN", "ON", "AT", "TO", "FOR",
            "BUY", "SELL", "HOLD", "GOOD", "BAD", "NSE", "BSE",
            "NIFTY", "SENSEX", "IPO", "PE", "EPS", "ROE", "ROA",
            "WHAT", "HOW", "WHY", "WHEN", "WHICH", "WHO", "CAN",
            "MY", "ME", "I", "YOU", "IT", "THIS", "THAT", "AND",
            "OR", "NOT", "FROM", "WITH", "ABOUT", "SHOULD",
        }

        for c in candidates:
            if c in common_words_to_skip:
                continue
            # If it looks like a plausible ticker (letters only, 2-15 chars)
            if re.match(r'^[A-Z]{2,15}$', c):
                return c

        return candidates[0] if candidates else None


    # =========================================================
    #  Fetch NSE Stock Data from Yahoo Finance
    # =========================================================

    def format_inr(self, value):
        """Converts number to Indian Crore/Lakh format."""
        if not value or value == "N/A":
            return "N/A"
        try:
            value = float(value)
            if value >= 1e12:
                return f"₹{value/1e7:.2f} Cr (₹{value/1e12:.2f} Lakh Cr)"
            elif value >= 1e7:
                return f"₹{value/1e7:.2f} Cr"
            elif value >= 1e5:
                return f"₹{value/1e5:.2f} Lakh"
            else:
                return f"₹{value:,.2f}"
        except:
            return str(value)

    def fetch_stock_data(self, ticker_ns: str) -> list[dict]:
        """
        Downloads NSE/BSE stock data from Yahoo Finance.
        ticker_ns: e.g. "RELIANCE.NS" or "RELIANCE.BO"
        Returns list of text chunks with metadata.
        """
        chunks = []
        clean_ticker = ticker_ns.replace(".NS", "").replace(".BO", "").upper()

        stock = yf.Ticker(ticker_ns)
        info  = stock.info

        # Validate: if no price data, this ticker probably doesn't exist
        if not info.get("currentPrice") and not info.get("regularMarketPrice"):
            if not info.get("previousClose"):
                print(f"  ⚠️ No price data found for {ticker_ns}")
                return []

        display_name = info.get("longName", clean_ticker)

        # ── CHUNK 1: Company Overview ──────────────────────
        chunks.append({
            "text": f"""
NSE STOCK: {clean_ticker} — {display_name}
Exchange: {info.get('exchange', 'NSE India')}
Sector: {info.get('sector', 'N/A')}
Industry: {info.get('industry', 'N/A')}
Headquarters: {info.get('city', 'N/A')}, {info.get('country', 'N/A')}
Employees: {str(info.get('fullTimeEmployees', 'N/A'))}
Website: {info.get('website', 'N/A')}
Business: {str(info.get('longBusinessSummary', 'N/A'))[:500]}
            """.strip(),
            "source": "company_overview",
            "ticker": clean_ticker
        })

        # ── CHUNK 2: Price Data ────────────────────────────
        chunks.append({
            "text": f"""
NSE STOCK: {clean_ticker} — Current Price (INR ₹)
Date: {datetime.now().strftime('%Y-%m-%d')}
Current Price: ₹{info.get('currentPrice', info.get('regularMarketPrice', 'N/A'))}
Previous Close: ₹{info.get('previousClose', 'N/A')}
Day High: ₹{info.get('dayHigh', 'N/A')}
Day Low: ₹{info.get('dayLow', 'N/A')}
52-Week High: ₹{info.get('fiftyTwoWeekHigh', 'N/A')}
52-Week Low: ₹{info.get('fiftyTwoWeekLow', 'N/A')}
50-Day Average: ₹{info.get('fiftyDayAverage', 'N/A')}
200-Day Average: ₹{info.get('twoHundredDayAverage', 'N/A')}
Volume: {str(info.get('volume', 'N/A'))}
Market Cap: {self.format_inr(info.get('marketCap'))}
Currency: INR (Indian Rupee ₹)
            """.strip(),
            "source": "price_data",
            "ticker": clean_ticker
        })

        # ── CHUNK 3: Valuation Ratios ──────────────────────
        chunks.append({
            "text": f"""
NSE STOCK: {clean_ticker} — Valuation Ratios
P/E Ratio (TTM): {info.get('trailingPE', 'N/A')}
Forward P/E: {info.get('forwardPE', 'N/A')}
PEG Ratio: {info.get('pegRatio', 'N/A')}
Price/Book: {info.get('priceToBook', 'N/A')}
Price/Sales: {info.get('priceToSalesTrailing12Months', 'N/A')}
EPS (TTM): ₹{info.get('trailingEps', 'N/A')}
EPS (Forward): ₹{info.get('forwardEps', 'N/A')}
Dividend Yield: {info.get('dividendYield', 'N/A')}
Dividend Rate: ₹{info.get('dividendRate', 'N/A')}
Beta: {info.get('beta', 'N/A')}
Book Value: ₹{info.get('bookValue', 'N/A')}
            """.strip(),
            "source": "valuation_ratios",
            "ticker": clean_ticker
        })

        # ── CHUNK 4: Financial Health ──────────────────────
        chunks.append({
            "text": f"""
NSE STOCK: {clean_ticker} — Financial Health (Indian Scale)
Total Revenue: {self.format_inr(info.get('totalRevenue'))}
Gross Profit: {self.format_inr(info.get('grossProfits'))}
EBITDA: {self.format_inr(info.get('ebitda'))}
Net Income: {self.format_inr(info.get('netIncomeToCommon'))}
Operating Cashflow: {self.format_inr(info.get('operatingCashflow'))}
Free Cashflow: {self.format_inr(info.get('freeCashflow'))}
Total Debt: {self.format_inr(info.get('totalDebt'))}
Total Cash: {self.format_inr(info.get('totalCash'))}
Debt/Equity: {info.get('debtToEquity', 'N/A')}
ROE: {info.get('returnOnEquity', 'N/A')}
ROA: {info.get('returnOnAssets', 'N/A')}
Profit Margin: {info.get('profitMargins', 'N/A')}
Revenue Growth (YoY): {info.get('revenueGrowth', 'N/A')}
Earnings Growth (YoY): {info.get('earningsGrowth', 'N/A')}
            """.strip(),
            "source": "financials",
            "ticker": clean_ticker
        })

        # ── CHUNK 5: Analyst Ratings ───────────────────────
        current  = info.get('currentPrice', 0) or 0
        target   = info.get('targetMeanPrice', 0) or 0
        upside   = f"{((target - current) / current * 100):.1f}%" if current and target else "N/A"

        chunks.append({
            "text": f"""
NSE STOCK: {clean_ticker} — Analyst Recommendations
Overall Rating: {str(info.get('recommendationKey', 'N/A')).upper()}
Target Price (Mean): ₹{info.get('targetMeanPrice', 'N/A')}
Target Price (High): ₹{info.get('targetHighPrice', 'N/A')}
Target Price (Low): ₹{info.get('targetLowPrice', 'N/A')}
Number of Analysts: {info.get('numberOfAnalystOpinions', 'N/A')}
Upside Potential from Current: {upside}
            """.strip(),
            "source": "analyst_ratings",
            "ticker": clean_ticker
        })

        # ── CHUNKS 6+: Recent News ─────────────────────────
        try:
            for idx, article in enumerate(stock.news[:5]):
                pub_date = datetime.fromtimestamp(
                    article.get('providerPublishTime', 0)
                ).strftime('%Y-%m-%d')
                chunks.append({
                    "text": f"""
NSE STOCK: {clean_ticker} — Recent News #{idx + 1}
Date: {pub_date}
Headline: {article.get('title', 'N/A')}
Publisher: {article.get('publisher', 'N/A')}
                    """.strip(),
                    "source": f"news_{idx}",
                    "ticker": clean_ticker
                })
        except Exception as e:
            print(f"  ⚠️ News fetch failed for {ticker_ns}: {e}")

        return chunks


    # =========================================================
    #  Bulk ingest (for manual "Load Stock Data" button)
    # =========================================================
    def ingest_stocks(self, tickers: list[str]) -> int:
        """
        Manually ingest a list of tickers.
        tickers: e.g. ["RELIANCE.NS", "TCS.NS"]
        """
        total = 0
        for ticker_ns in tickers:
            clean = ticker_ns.replace(".NS", "").replace(".BO", "").upper()
            # Force refresh even if fresh
            self._ingested_at.pop(clean, None)
            status = self.auto_ingest_if_needed(clean)
            print(f"  {status}")
            if "chunks" in status:
                total += self.collection.count()
        return self.collection.count()


    # =========================================================
    #  Retrieve relevant chunks from ChromaDB
    # =========================================================
    def retrieve_relevant_chunks(self, question: str,
                                  ticker_hint: str = None,
                                  n_results: int = 8):
        """
        Finds the most relevant chunks for a question.
        If ticker_hint is given, prioritises chunks from that ticker.
        """
        total = self.collection.count()
        if total == 0:
            return [], []

        n = min(n_results, total)

        # If we know the ticker, filter to only its chunks first
        if ticker_hint:
            try:
                ticker_results = self.collection.query(
                    query_texts=[question],
                    n_results=min(n, total),
                    where={"ticker": ticker_hint.upper()}
                )
                if ticker_results["documents"][0]:
                    texts   = ticker_results["documents"][0]
                    metas   = ticker_results["metadatas"][0]
                    sources = [f"{m.get('ticker','?')} → {m.get('source','?')}" for m in metas]
                    return texts, sources
            except:
                pass  # Fall through to general search

        # General semantic search across all tickers
        results = self.collection.query(
            query_texts=[question],
            n_results=n
        )
        texts   = results["documents"][0]
        metas   = results["metadatas"][0]
        sources = [f"{m.get('ticker','?')} → {m.get('source','?')}" for m in metas]
        return texts, sources


    # =========================================================
    #  ASK — Full RAG pipeline with auto-ingest
    # =========================================================
    def ask(self, question: str, ticker_hint: str = None) -> tuple[str, list, str]:
        """
        Main entry point. Does everything automatically:
        1. Detects ticker in question (or uses ticker_hint)
        2. Auto-ingests from Yahoo Finance if not in ChromaDB
        3. Retrieves relevant chunks
        4. Calls Groq LLM
        5. Returns (answer, sources, ingest_status)

        ticker_hint: Clean ticker from frontend (e.g. "RELIANCE")
                     If None, tries to detect from question text
        """
        ingest_status = ""

        # ── Step 1: Figure out which stock is being asked about ──
        ticker = ticker_hint
        if not ticker:
            ticker = self._extract_ticker_from_question(question)

        # ── Step 2: Auto-ingest if needed ────────────────────────
        if ticker:
            ingest_status = self.auto_ingest_if_needed(ticker.upper())
            print(f"  [{ingest_status}]")

        # ── Step 3: Retrieve relevant chunks ─────────────────────
        chunks, sources = self.retrieve_relevant_chunks(
            question,
            ticker_hint=ticker
        )

        if not chunks:
            return (
                "⚠️ No stock data found. Please try again — "
                "if the ticker is valid, data will be fetched automatically!",
                [],
                ingest_status
            )

        # ── Step 4: Build prompt ──────────────────────────────────
        context     = "\n\n---\n\n".join(chunks)
        user_prompt = f"""Here is the latest NSE India stock data, including recent news headlines and financials:

{context}

Based ONLY on the above data, answer this question:
{question}

Ensure you provide a clear assessment of how the recent news impacts the stock, and provide definitive actionable "When to Buy" and "When to Sell" price target logic based on the provided data."""

        # ── Step 5: Call Groq LLM ─────────────────────────────────
        response = self.groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user",   "content": user_prompt}
            ],
            temperature=0.2,
            max_tokens=800
        )

        answer = response.choices[0].message.content
        return answer, sources, ingest_status


    # =========================================================
    #  Utility
    # =========================================================
    def get_stocks_in_db(self) -> list[str]:
        """Returns sorted list of all tickers currently in ChromaDB."""
        try:
            metas   = self.collection.get()["metadatas"]
            tickers = sorted({m["ticker"] for m in metas if "ticker" in m})
            return tickers
        except:
            return []

    def get_stock_count(self) -> int:
        """Returns total number of chunks in ChromaDB."""
        try:
            return self.collection.count()
        except:
            return 0
