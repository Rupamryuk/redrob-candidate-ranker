# India Runs Hackathon - Data & AI Track

This repository contains our team's submission for the India Runs Hackathon, focusing on building an intelligent, production-ready candidate ranking system.

## Approach

Our architecture solves the "Senior AI Engineer" matching problem using a combination of dense vector retrieval and behavioral signal weighting. It explicitly penalizes "honeypot" keyword stuffers by checking profile activity and timeline plausibility.

1. **Pre-computation (Offline)**: We extract semantic features (profile summaries, headlines, careers) and embed them using `all-MiniLM-L6-v2`. We store these in a local FAISS index. We also run a heuristic honeypot detector.
2. **Ranking Phase (Online < 5 mins)**: We execute a FAISS search to get the top semantic matches, then adjust scores using the Redrob behavioral signals (e.g., recruiter response rate, last active date).
3. **Reasoning Engine**: A fast, template-driven engine dynamically generates specific reasoning for the top 100 based on their parsed metadata to guarantee zero hallucination and adhere to the CPU limit.

## Setup

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Pre-process Data (Run once offline):**
   This script parses `candidates.jsonl`, computes sentence embeddings, and creates `candidates.faiss` and `metadata.parquet`.
   *Note: This step may take 30-60 minutes depending on your CPU, as it computes 100k embeddings.*
   ```bash
   python data_preprocessing.py
   ```

## Reproducing the Submission

To generate the final `submission.csv` on the CPU within the 5-minute constraint:
```bash
python ranker.py --candidates ./candidates.jsonl --out ./submission.csv
```

## Sandbox App

We provide a beautiful, custom-built, interactive AI Sandbox App to demo the ranking system in real-time. It runs on a Flask backend and features a modern, responsive HTML/CSS/JS frontend.

### How to Run
1. Start the Flask server:
   ```bash
   python server.py
   ```
   *Note: On startup, the server preloads the 500MB SentenceTransformer model and 150MB FAISS index into memory to ensure near-instantaneous API response times (~0.1 seconds).*

2. Open the app in your browser:
   Go to [http://localhost:5000](http://localhost:5000)

> [!WARNING]
> **Do not open `index.html` directly or use VS Code Live Server.** The Sandbox App relies on the active Python/Flask backend (`server.py`) to run the ML models and process the vector database queries. Opening the files via Live Server or directly in the browser will result in API connection errors. You must access it through `http://localhost:5000`.
