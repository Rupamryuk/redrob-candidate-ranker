import time
import os
import faiss
import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
from reasoning_engine import generate_reasoning
import argparse

jd_core_global = (
    "Senior AI Engineer Founding Team. Deep technical depth in modern ML systems "
    "embeddings, retrieval, ranking, LLMs, fine-tuning. Production experience with "
    "embeddings-based retrieval systems (sentence-transformers, OpenAI embeddings). "
    "Production experience with vector databases or hybrid search infrastructure "
    "(Pinecone, Weaviate, FAISS). Strong Python. Evaluation frameworks for ranking "
    "(NDCG, MRR, A/B testing). 5-9 years experience at product companies."
)

def init_ranker(faiss_path="candidates.faiss", meta_path="metadata.parquet"):
    print("Pre-loading embedding model for JD...")
    model = SentenceTransformer('all-MiniLM-L6-v2')
    jd_embedding = model.encode([jd_core_global], convert_to_numpy=True)
    faiss.normalize_L2(jd_embedding)

    print("Pre-loading candidate index and metadata into memory...")
    if not os.path.exists(faiss_path) or not os.path.exists(meta_path):
        raise FileNotFoundError("FAISS index or metadata missing.")
    
    index = faiss.read_index(faiss_path)
    df_meta = pd.read_parquet(meta_path)
    print("Ranker initialized perfectly!")
    return jd_embedding, index, df_meta, jd_core_global

def run_ranking(candidates_file, output_file, faiss_path="candidates.faiss", meta_path="metadata.parquet", preloaded=None):
    start_time = time.time()
    
    if preloaded:
        jd_embedding, index, df_meta, jd_core = preloaded
    else:
        print("Initializing ranker (Cold Start)...")
        jd_embedding, index, df_meta, jd_core = init_ranker(faiss_path, meta_path)

    print("Performing vector search...")
    k = 2000
    distances, indices = index.search(jd_embedding, k)
    
    top_indices = indices[0]
    top_distances = distances[0]
    
    # Extract candidate data
    candidates = df_meta.iloc[top_indices].copy()
    candidates['vector_score'] = top_distances
    
    print("Applying behavioral heuristics and re-ranking...")
    # Calculate final score:
    # final_score = (vector_score * 0.7) + (behavioral_score * 0.3)
    # Penalize honeypots heavily
    
    def calculate_final_score(row):
        score = (row['vector_score'] * 0.6) + (row['behavioral_score'] * 0.4)
        if row['is_honeypot']:
            score -= 10.0 # Huge penalty
        return score

    candidates['final_score'] = candidates.apply(calculate_final_score, axis=1)
    
    # Sort by final score
    candidates = candidates.sort_values(by='final_score', ascending=False)
    
    # Get top 100
    top_100 = candidates.head(100).copy()
    top_100['rank'] = range(1, 101)
    
    # Generate reasoning
    print("Generating reasoning...")
    reasoning_list = []
    for _, row in top_100.iterrows():
        reason = generate_reasoning(row.to_dict(), row['rank'], row['final_score'], jd_core)
        reasoning_list.append(reason)
        
    top_100['reasoning'] = reasoning_list
    
    # Ensure score is monotonically non-increasing and scaled neatly (optional, but good for looks)
    # We'll normalize scores to be between 0.99 and 0.80 roughly
    max_score = top_100['final_score'].max()
    min_score = top_100['final_score'].min()
    
    # Actually, the rules just say "monotonically non-increasing". 
    # Since we sorted by final_score descending, it already is.
    # We will map it to [0.5, 1.0]
    if max_score > min_score:
        top_100['score'] = 0.5 + 0.5 * ((top_100['final_score'] - min_score) / (max_score - min_score))
    else:
        top_100['score'] = 0.99
        
    # Format output
    output_df = top_100[['candidate_id', 'rank', 'score', 'reasoning']]
    
    print(f"Saving submission to {output_file}...")
    output_df.to_csv(output_file, index=False)
    
    elapsed = time.time() - start_time
    print(f"Ranking complete in {elapsed:.2f} seconds!")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidates", type=str, default="candidates.jsonl")
    parser.add_argument("--out", type=str, default="submission.csv")
    args = parser.parse_args()
    
    run_ranking(args.candidates, args.out)
