#!/usr/import/env python3
"""
Standalone ranking script for the Hackathon.
This script strictly adheres to the "no network" rule and produces the required `submission.csv` format.
"""

import argparse
import csv
import json
import os
import sys

from offline_ranker import score_candidate

def main():
    parser = argparse.ArgumentParser(description="Offline Ranker for Hackathon")
    parser.add_argument("--candidates", required=True, help="Path to candidates.jsonl")
    parser.add_argument("--out", required=True, help="Path to output submission.csv")
    parser.add_argument("--jd", required=False, default="", help="Path to job_description (optional)")
    args = parser.parse_args()
    
    if not os.path.exists(args.candidates):
        print(f"Error: Candidates file {args.candidates} not found.")
        sys.exit(1)
        
    jd_text = ""
    if args.jd and os.path.exists(args.jd):
        with open(args.jd, 'r', encoding='utf-8', errors='ignore') as f:
            jd_text = f.read()
            
    print(f"Loading candidates from {args.candidates}...")
    candidates = []
    with open(args.candidates, 'r', encoding='utf-8') as f:
        if args.candidates.endswith('.jsonl'):
            for line in f:
                if line.strip():
                    candidates.append(json.loads(line))
        else:
            candidates = json.load(f)
                
    print(f"Scoring {len(candidates)} candidates...")
    scored = []
    for cand in candidates:
        result = score_candidate(cand, jd_text)
        scored.append(result)
        
    # Sort by score descending. If tie, sort by candidate_id ascending.
    scored.sort(key=lambda x: (-x['score'], x['candidate_id']))
    
    # We must pick exactly top 100 for the submission according to validate_submission.py
    # "Each rank 1-100 must appear exactly once"
    top_100 = scored[:100]
    
    print(f"Writing top 100 results to {args.out}...")
    with open(args.out, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["candidate_id", "rank", "score", "reasoning"])
        
        for idx, s in enumerate(top_100):
            rank = idx + 1
            # Reasoning is provided by offline_ranker
            writer.writerow([s['candidate_id'], rank, f"{s['score']:.4f}", s['reasoning']])
            
    print("Done! Valid submission generated.")

if __name__ == "__main__":
    main()
