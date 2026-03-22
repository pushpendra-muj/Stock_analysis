# NSE India Stock AI - RAG Pipeline

An AI-powered RAG (Retrieval-Augmented Generation) pipeline for analyzing Indian NSE stocks using fundamental data and recent news.

## Features
* **Auto-Ingestion**: Automatically fetches live stock data and news from Yahoo Finance for any queried NSE stock.
* **Vector Database**: Uses ChromaDB to efficiently store and retrieve relevant financial chunks.
* **Smart Recommendations**: Evaluates financial metrics and recent news sentiment to provide definitive BUY/HOLD/SELL advice.
* **Zero API Costs**: Uses the Groq Llama-3 API for lightning-fast, high-quality free inference.

## Quick Start

1. **Clone the repository:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   cd YOUR_REPO_NAME
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   # source venv/bin/activate  # On Mac/Linux
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Add your Groq API Key:**
   Set the `GROQ_API_KEY` system environment variable, or modify it in `rag_pipeline.py`.

5. **Run the server:**
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

6. **Open the App:**
   Visit [http://localhost:8000](http://localhost:8000) in your browser.

## Deployment Notes
- The `chroma_db` folder is safely ignored by `.gitignore` so your vector database chunks are not uploaded to GitHub.
- If deploying to a cloud provider like Render or Railway, ensure your `.env` variables contain the `GROQ_API_KEY`.
