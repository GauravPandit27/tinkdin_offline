import logging
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import io
import json
import time

from offline_ranker import score_candidate, extract_keywords

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("tinkdin_api")

app = FastAPI(title="Tinkdin API (Offline Hackathon)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from typing import Optional

@app.post("/api/analyze-jd")
async def api_analyze_jd(
    jd_text: Optional[str] = Form(None),
    jd_file: Optional[UploadFile] = File(None)
):
    logger.info("Received request to /api/analyze-jd")
    final_jd_text = ""
    if jd_text and jd_text.strip():
        final_jd_text = jd_text
        logger.info("Using provided JD text")
    elif jd_file:
        file_bytes = await jd_file.read()
        final_jd_text = file_bytes.decode("utf-8", errors="ignore")
        logger.info(f"Using provided JD file: {jd_file.filename}")
        
    if not final_jd_text or not final_jd_text.strip():
        logger.warning("No JD text or file provided. Proceeding without JD keywords.")
        final_jd_text = ""
        
    keywords = list(extract_keywords(final_jd_text))
    logger.info(f"Extracted {len(keywords)} keywords from JD")
    return {"jd_analysis": {"keywords": keywords, "original_text": final_jd_text}}

@app.post("/api/process-candidates")
async def api_process_candidates(
    file: UploadFile = File(...),
    jd_analysis: str = Form(...)
):
    start_time = time.time()
    logger.info(f"Received request to /api/process-candidates for file: {file.filename}")
    try:
        jd_data = json.loads(jd_analysis)
        jd_text = jd_data.get("original_text", "")
    except Exception:
        jd_text = ""

    try:
        candidates = []
        if file.filename.endswith('.jsonl'):
            logger.info("Parsing JSONL file line-by-line to save memory...")
            for line_bytes in file.file:
                line = line_bytes.decode('utf-8').strip()
                if line:
                    candidates.append(json.loads(line))
        else:
            logger.info("Parsing standard JSON file")
            file_bytes = await file.read()
            content = file_bytes.decode('utf-8')
            candidates = json.loads(content)
            
        logger.info(f"Successfully loaded {len(candidates)} candidates. Beginning scoring...")
            
        results = []
        for cand in candidates:
            scorecard = score_candidate(cand, jd_text)
            results.append({
                "candidate": scorecard["name"] or scorecard.get("candidate_id"),
                "file_bytes": "", 
                "scorecard": {
                    "match_score": int(scorecard["score"] * 100),
                    "reasoning": scorecard["reasoning"],
                    "extracted_skills": scorecard["skills"],
                    "extracted_experience": f"{scorecard['yoe']} years",
                    "contact_email": None,
                    "contact_phone": None,
                    "strengths": ["Strong offline match"] if scorecard["score"] > 0.6 else [],
                    "weaknesses": []
                },
                "github_stats": {"Activity Score": scorecard["github_score"]} if scorecard["github_score"] > 0 else {},
                "all_links": [],
                "raw_candidate": cand
            })
            
        elapsed = time.time() - start_time
        logger.info(f"Processed and scored {len(candidates)} candidates in {elapsed:.2f} seconds.")
        return {"results": results}
    except Exception as e:
        logger.error(f"Error processing candidates: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
