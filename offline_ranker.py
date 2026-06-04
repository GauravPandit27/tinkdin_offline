import json
import re

def extract_keywords(text):
    if not text:
        return set()
    # Simple keyword extraction (words > 3 chars)
    words = re.findall(r'\b[a-zA-Z0-9]{3,}\b', text.lower())
    return set(words)

def score_candidate(candidate, jd_text=""):
    """
    Scores a candidate dictionary (from JSON/JSONL) using an offline, rule-based approach.
    """
    score = 0.0
    reasoning_parts = []
    
    profile = candidate.get("profile", {})
    skills = candidate.get("skills", [])
    signals = candidate.get("redrob_signals", {})
    
    jd_keywords = extract_keywords(jd_text)
    
    # 1. Experience
    yoe = profile.get("years_of_experience", 0)
    if yoe > 0:
        # Cap experience points at 20 (assuming 10 years is optimal for max points)
        yoe_score = min(yoe * 2, 20)
        score += yoe_score
        reasoning_parts.append(f"{yoe} yrs exp")
    
    # 2. Redrob Signals
    # Completeness (0-100) -> max 10 points
    completeness = signals.get("profile_completeness_score", 0)
    if completeness > 0:
        score += (completeness / 100) * 10
        
    # GitHub activity (-1 to 100) -> max 20 points
    gh_score = signals.get("github_activity_score", -1)
    if gh_score > 0:
        score += (gh_score / 100) * 20
        if gh_score > 50:
            reasoning_parts.append("strong GitHub")
            
    # Interview/Response rates -> max 10 points
    resp_rate = signals.get("recruiter_response_rate", 0)
    if resp_rate > 0:
        score += resp_rate * 10
        reasoning_parts.append(f"response rate {resp_rate:.2f}")

    # 3. Skills Match
    skill_points = 0
    matched_skills = 0
    for skill in skills:
        name = skill.get("name", "").lower()
        prof = skill.get("proficiency", "beginner")
        endorsements = skill.get("endorsements", 0)
        
        prof_multiplier = {"beginner": 1, "intermediate": 2, "advanced": 3, "expert": 4}.get(prof, 1)
        
        # If JD is provided, only score skills that match JD keywords (loosely)
        is_match = True
        if jd_keywords:
            is_match = any(word in name for word in jd_keywords) or name in jd_keywords
            
        if is_match:
            skill_score = prof_multiplier + min(endorsements * 0.1, 5)
            skill_points += skill_score
            matched_skills += 1
            
    # Cap skill points at 40
    skill_points = min(skill_points, 40)
    score += skill_points
    if matched_skills > 0:
        reasoning_parts.append(f"{matched_skills} relevant skills")
        
    # Normalize score to 100 if it exceeds
    score = min(score, 100) / 100.0  # Output as 0.0 to 1.0 (or we can keep 0-100)
    # The hackathon expects a float, typically between 0 and 1, or 0 and 100.
    # Let's keep it 0.0 to 1.0, wait, the sample output was 0.9920 etc. So 0.0 to 1.0.
    
    title = profile.get("current_title", "Professional")
    reasoning = f"{title} with " + "; ".join(reasoning_parts) + "."
    if not reasoning_parts:
        reasoning = f"{title} with standard profile."
        
    return {
        "candidate_id": candidate.get("candidate_id"),
        "score": round(score, 4),
        "reasoning": reasoning,
        "name": profile.get("anonymized_name", "Unknown"),
        "title": title,
        "skills": [s.get("name") for s in skills][:5], # top 5 skills
        "github_score": gh_score,
        "yoe": yoe
    }
