import json
import gzip
import os
import pandas as pd
import numpy as np
from tqdm import tqdm
from sentence_transformers import SentenceTransformer
import faiss
from utils.honeypot_detector import is_honeypot, calculate_behavioral_score

def preprocess_data(input_file, output_faiss, output_metadata):
    print("Loading embedding model (all-MiniLM-L6-v2)...")
    model = SentenceTransformer('all-MiniLM-L6-v2')
    
    candidates = []
    texts_to_embed = []
    
    print(f"Reading candidates from {input_file}...")
    opener = gzip.open if input_file.endswith('.gz') else open
    
    # Check if file exists
    if not os.path.exists(input_file):
        print(f"Error: {input_file} not found.")
        return

    with opener(input_file, 'rt', encoding='utf-8') as f:
        for line in tqdm(f, desc="Parsing candidates"):
            line = line.strip()
            if not line:
                continue
            cand = json.loads(line)
            
            # Run honeypot check
            honeypot_flag = is_honeypot(cand)
            
            # Compute behavioral score
            behav_score = calculate_behavioral_score(cand.get('redrob_signals', {}))
            
            # Extract text for embedding
            profile = cand.get('profile', {})
            headline = profile.get('headline', '')
            summary = profile.get('summary', '')
            
            career = cand.get('career_history', [])
            career_text = " ".join([f"{r.get('title','')} at {r.get('company','')} ({r.get('duration_months',0)} months): {r.get('description','')}" for r in career[:3]])
            
            skills = cand.get('skills', [])
            skills_text = ", ".join([s.get('name', '') for s in skills if s.get('proficiency') in ('advanced', 'expert')])
            
            # Combine into a single text document
            doc_text = f"Title: {headline}. Summary: {summary}. Experience: {career_text}. Top Skills: {skills_text}."
            
            # Store metadata
            candidates.append({
                'candidate_id': cand.get('candidate_id'),
                'is_honeypot': honeypot_flag,
                'behavioral_score': behav_score,
                'years_of_experience': profile.get('years_of_experience', 0),
                'current_title': profile.get('current_title', ''),
                'doc_text': doc_text  # useful for cross-encoder later
            })
            texts_to_embed.append(doc_text)
            
            # For demonstration, we break early if doing a dry run.
            # Remove this break in production
            # if len(candidates) > 1000: break

    print(f"Loaded {len(candidates)} candidates.")
    
    # Compute embeddings
    print("Computing embeddings... (This might take a while)")
    embeddings = model.encode(texts_to_embed, batch_size=256, show_progress_bar=True, convert_to_numpy=True)
    
    # Create FAISS index
    print("Building FAISS index...")
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension)  # Inner product for cosine sim if normalized
    faiss.normalize_L2(embeddings)
    index.add(embeddings)
    
    # Save index
    print(f"Saving FAISS index to {output_faiss}...")
    faiss.write_index(index, output_faiss)
    
    # Save metadata
    print(f"Saving metadata to {output_metadata}...")
    df = pd.DataFrame(candidates)
    df.to_parquet(output_metadata, index=False)
    
    print("Preprocessing complete!")

if __name__ == "__main__":
    # Point this to the actual candidates file
    input_file = "candidates.jsonl"
    if not os.path.exists(input_file) and os.path.exists("candidates.jsonl.gz"):
        input_file = "candidates.jsonl.gz"
        
    preprocess_data(input_file, "candidates.faiss", "metadata.parquet")
