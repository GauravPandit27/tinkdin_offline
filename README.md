# 🎯 Tinkdin (Hackathon Edition)

**Tinkdin** is an offline, rule-based candidate ranking and shortlisting dashboard designed specifically for the Redrob Intelligent Candidate Discovery Challenge. 

By pairing a fast, deterministic offline ranking algorithm with a lightning-fast, zero-scroll **"Tinder-style" swipe interface**, Tinkdin turns hours of tedious dataset reviewing into a fast, intuitive experience.

---

## 🟢 Our Solution

Tinkdin analyzes the core requirements of a Job Description (JD) and deeply evaluates a candidate's rich profile data (`.jsonl` dataset) to generate a qualitative score offline without any network dependencies.

### ✨ Key Features

* **🧠 Offline Rule-Based Scoring:** Completely offline scoring engine that complies with the strict hackathon "no-network" and "no-GPU" rules. It evaluates candidates based on explicitly provided skills, experience, and Redrob signals.
* **⚡ Tinder-Style Swipe UI:** Designed for extreme efficiency on desktop. Recruiters see a single, highly dense candidate card with the offline score reasoning and live stats. No scrolling required—just click **❌ Pass** or **💚 Shortlist**.
* **📁 JSONL Dataset Support:** Natively supports parsing the massive 100,000+ candidate `.jsonl` datasets through memory-optimized streaming.
* **🚀 Instant Submission Generator:** Includes a standalone CLI script (`rank.py`) to instantly generate the perfectly formatted `submission.csv` for the hackathon.

---

## 🛠️ Technology Stack

| Component | Technology Used |
| :--- | :--- |
| **Frontend / UI** | React + Vite |
| **Backend API** | FastAPI (Python) |
| **Ranking Engine** | Python (Offline Rule-Based Heuristics) |

---

## 🚀 Getting Started

Follow these steps to set up and run Tinkdin locally.

### 1. Create a Virtual Environment & Install Dependencies
```bash
# On Windows
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Launch the Backend API
The backend must run inside the virtual environment.
```bash
.\venv\Scripts\python.exe -m uvicorn api:app --reload --port 8000
```

### 3. Launch the React Frontend
Open a new terminal window.
```bash
cd frontend
npm install
npm run dev
```

### 4. How to Use the UI
1. Open your browser and navigate to the local URL (usually `http://localhost:5173` or `http://localhost:5174`).
2. Upload the **Hackathon Candidate Dataset** (`candidates.jsonl`).
3. (Optional) Provide Job Description keywords.
4. Click **"Rank Candidates"**.
5. Swipe through the offline-ranked candidates!

---

## 🏆 Generating the Final Hackathon Submission

To generate the final `submission.csv` containing the Top 100 candidates (without launching the UI):

```bash
.\venv\Scripts\python.exe rank.py --candidates "path\to\candidates.jsonl" --out submission.csv
```
This will process all candidates instantly and output a file guaranteed to pass the hackathon's `validate_submission.py` script.
