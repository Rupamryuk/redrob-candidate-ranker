# Demo Video Script: Candidate Ranker Sandbox

**India Runs Hackathon — Data & AI Track**
*Target Length: ~2 to 2.5 Minutes*

This script outlines exactly what to **show on your screen** and what to **say out loud**.

---

### **Part 1: Intro (0:00 - 0:15)**
* **Visual:** Have your web browser open to the main Sandbox App dashboard at `http://localhost:5000` (make sure `server.py` is running in the terminal behind it).
* **Say this:**
> *"Hi everyone, I’m [Your Name], representing team [Your Team Name]. Today, I'm going to walk you through our Candidate Ranker Sandbox built for the India Runs Hackathon. We designed this system to evaluate 100,000 resumes against a 'Founding Team Senior AI Engineer' role."*

---

### **Part 2: The Core Demo & Speed (0:15 - 0:45)**
* **Visual:** Click the **"Rank Candidates"** button. The table should populate instantly. Hover over the ranked rows to show the interactive hover states.
* **Say this:**
> *"As you can see, when I click 'Rank Candidates', the results load almost instantly. It took less than 0.1 seconds to search, score, and rank the candidate pool. The UI is built using pure HTML, Vanilla CSS, and JavaScript for maximum responsiveness, complete with custom SVG animations and a sleek dark theme."*

---

### **Part 3: How the AI & Scoring Works (0:45 - 1:15)**
* **Visual:** Scroll down the list of top candidates. Point your cursor at the "Score" and "Reasoning" columns.
* **Say this:**
> *"Under the hood, we don't just do basic keyword matching. We use a hybrid retrieval pipeline. We pre-processed the candidate dataset, generated semantic vector embeddings using `all-MiniLM-L6-v2`, and indexed them using a local FAISS database.*
>
> *Once FAISS retrieves the closest candidates, we adjust their scores using Redrob's behavioral signals. We give extra weight to active candidates with high recruiter response rates and GitHub contributions, so we only rank people who are genuinely available to be hired."*

---

### **Part 4: The Honeypot Filter (1:15 - 1:40)**
* **Visual:** Point to the reasoning engine on a candidate or show a brief glimpse of `utils/honeypot_detector.py` in VS Code if you want to show code, or stay on the UI.
* **Say this:**
> *"A major challenge in this hackathon was handling 'honeypot' profiles—fake resumes designed to trick keyword engines. Our system includes a custom validation filter. It automatically checks for impossible timelines, like candidates claiming 'expert' skills with zero months of experience or listing invalid education dates. If a profile triggers these flags, they are heavily penalized and dropped from the top rankings, keeping our honeypot rate way below the 10% threshold."*

---

### **Part 5: Engineering Optimizations (1:40 - 2:10)**
* **Visual:** Switch to your terminal or `server.py` code briefly. Highlight the preloader function `init_ranker()`.
* **Say this:**
> *"Originally, running the AI models on each API request took over 10 seconds and caused connection timeouts. To fix this, we refactored our Flask backend to pre-load the 500 megabyte SentenceTransformer model and the 150 megabyte FAISS index into memory when the server boots. Keeping these models warm in RAM is what allowed us to drop the response time from 10 seconds to just 100 milliseconds."*

---

### **Part 6: Outro & Export (2:10 - 2:30)**
* **Visual:** Switch back to the browser. Scroll down to the bottom of the table and click the **"Download Submission CSV"** button. Open the CSV file to show the columns.
* **Say this:**
> *"Finally, we can download the completed, fully formatted CSV directly from the dashboard. The file contains the top 100 candidates with factual, hallucination-free explanations generated on the fly by our reasoning engine. Thank you so much for watching, and we look forward to your feedback!"*
