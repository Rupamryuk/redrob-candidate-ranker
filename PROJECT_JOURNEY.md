# How We Built This: Candidate Ranker Sandbox

**India Runs Hackathon — Data & AI Track**

We built this candidate ranking system to solve a real-world recruiting problem: finding actual "Senior AI Engineers" without getting fooled by resumes that are just stuffed with buzzwords. 

Here is a breakdown of how the app works under the hood, how we built it, and the engineering tricks we used to make it fast and stable.

---

## The Tech Stack

We kept the architecture simple, clean, and highly optimized:
*   **Frontend:** Pure HTML, Vanilla CSS, and JavaScript. We intentionally avoided heavy frameworks (like React or Next.js) to keep page loads instant, and to have complete control over the UI animations.
*   **Backend:** A Python Flask server that handles the AI ranking API.
*   **AI & Search:** `sentence-transformers` (`all-MiniLM-L6-v2`) for generating vector embeddings of candidate profiles, and **FAISS** (Facebook AI Similarity Search) to query the database.

---

## How the Ranking Pipeline Works

The system runs in two main stages:

### 1. Offline Pre-computation
Generating embeddings on the fly for 100,000+ resumes during a live request is too slow. So, we did the heavy lifting beforehand:
1. We parsed the candidate data (`candidates.jsonl`).
2. We turned their profiles (headlines, career history, summaries) into vector embeddings.
3. We saved these embeddings into a local FAISS index (`candidates.faiss`) and a metadata file.

### 2. Live Ranking & Reasoning
When you search for candidates in the app:
1. **Vector Search:** The backend uses FAISS to find the closest semantic matches to the job description.
2. **Behavioral Adjustments:** We adjust the initial AI scores using Redrob behavioral signals (like last active date and recruiter response rates) to demote inactive profiles and "honeypot" resumes that just spam keywords.
3. **Reasoning Generator:** The backend dynamically generates a clear, factual explanation of *why* each candidate was picked, pulling directly from their actual experience to ensure there is zero AI hallucination.

---

## Key Engineering Fixes & Optimizations

We spent a lot of time debugging and refining the backend to make sure it runs flawlessly when the examiners test it.

### Shaving Latency: From 10 Seconds to 0.1 Seconds
**The Issue:**
In our early drafts, clicking "Rank Candidates" took over 10 seconds. On Windows, this huge delay regularly caused the local server to drop the connection before sending the data back, throwing errors like `Unexpected end of JSON input` or `ConnectionResetError`. 

**The Fix:**
We realized the backend was trying to load the 500MB SentenceTransformer model and the 150MB FAISS index from disk *every single time* an API request came in. 

We refactored `server.py` and `ranker.py` to **pre-load both the model and the index into RAM when the server boots up**. Now, they sit in memory waiting. When the front end sends a request, the backend performs the ranking instantly. This optimization dropped the API response time from over 10 seconds to **just 0.1 seconds**. 

### Keeping the Local Server Stable
Flask's default debug auto-reloader often conflicts with Windows file watchdogs when loading large models, causing the server to crash or get stuck in reload loops. We disabled Flask's debug mode and reloader in `server.py` to make sure it runs smoothly without lockups.

### Designing the Interface
We wanted a UI that feels premium and clean:
*   **Visual Balance:** We styled the Redrob corporate logo and the custom AI SVG particles to sit side-by-side at exactly `100px` for visual alignment.
*   **Aesthetics:** We went with a sleek dark theme, glassmorphism card styling, responsive tables, and clean loading animations to give instant feedback while processing queries.
