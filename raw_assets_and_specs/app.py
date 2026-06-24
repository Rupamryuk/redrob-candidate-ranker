import streamlit as st
import pandas as pd
import time
import os
import faiss
from sentence_transformers import SentenceTransformer
from ranker import run_ranking
import json

st.set_page_config(page_title="India Runs - Candidate Ranker Sandbox", page_icon="🚀", layout="wide")

def set_custom_css():
    st.markdown("""
    <style>
    /* Global Background and Fonts */
    .stApp {
        background-color: transparent !important;
        font-family: 'Inter', sans-serif;
    }
    
    /* Header Styles */
    h1 {
        color: #fff !important;
        text-align: center;
        text-shadow: 0 0 20px rgba(52, 152, 219, 0.5);
        font-weight: 800;
        margin-bottom: 2rem !important;
    }
    
    /* Glassmorphism Containers */
    div.stTextArea > div, div.stDataFrame > div {
        background: rgba(30, 30, 40, 0.6) !important;
        backdrop-filter: blur(12px) !important;
        -webkit-backdrop-filter: blur(12px) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
        padding: 10px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
    }
    
    /* Button Styling */
    div.stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border: none !important;
        padding: 0.75rem 2rem !important;
        border-radius: 50px !important;
        font-weight: bold !important;
        font-size: 1.1rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(118, 75, 162, 0.4) !important;
        width: 100%;
    }
    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(118, 75, 162, 0.6) !important;
    }
    
    /* Download Button override */
    div.stDownloadButton > button {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%) !important;
        color: #1a1a1a !important;
        box-shadow: 0 4px 15px rgba(56, 239, 125, 0.4) !important;
    }
    div.stDownloadButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(56, 239, 125, 0.6) !important;
    }
    
    /* Success Message */
    div.stAlert > div {
        background: rgba(46, 204, 113, 0.2) !important;
        backdrop-filter: blur(10px) !important;
        border: 1px solid rgba(46, 204, 113, 0.4) !important;
        color: #e8f8f5 !important;
        border-radius: 12px !important;
    }
    </style>
    """, unsafe_allow_html=True)

def set_bg_particles():
    import streamlit.components.v1 as components
    particle_js = """
    <script>
    var parentDoc = window.parent.document;
    if (!parentDoc.getElementById('particles-container')) {
        var container = parentDoc.createElement('div');
        container.id = 'particles-container';
        container.style.position = 'fixed';
        container.style.top = '0';
        container.style.left = '0';
        container.style.width = '100vw';
        container.style.height = '100vh';
        container.style.zIndex = '-1';
        container.style.backgroundColor = '#0e1117';
        parentDoc.body.insertBefore(container, parentDoc.body.firstChild);

        var script = parentDoc.createElement('script');
        script.src = 'https://cdn.jsdelivr.net/particles.js/2.0.0/particles.min.js';
        script.onload = function() {
            window.parent.particlesJS("particles-container", {
              "particles": {
                "number": {"value": 80},
                "color": {"value": "#ffffff"},
                "shape": {"type": "circle"},
                "opacity": {"value": 0.5, "random": false},
                "size": {"value": 3, "random": true},
                "line_linked": {"enable": true, "distance": 150, "color": "#ffffff", "opacity": 0.4, "width": 1},
                "move": {"enable": true, "speed": 2, "direction": "none", "random": false, "straight": false, "out_mode": "out", "bounce": false}
              },
              "interactivity": {
                "detect_on": "canvas",
                "events": {
                  "onhover": {"enable": true, "mode": "grab"},
                  "onclick": {"enable": true, "mode": "push"},
                  "resize": true
                },
                "modes": {
                  "grab": {"distance": 140, "line_linked": {"opacity": 1}},
                  "push": {"particles_nb": 4}
                }
              },
              "retina_detect": true
            });
        };
        parentDoc.head.appendChild(script);
    }
    </script>
    """
    components.html(particle_js, height=0)

set_custom_css()
set_bg_particles()

st.title("🚀 India Runs Hackathon - Data & AI Track Sandbox")
st.markdown("""
Welcome to the interactive sandbox. This demonstrates the candidate ranking pipeline.
Due to hosting constraints, this sandbox works on a pre-computed subset of the candidates.
""")

jd_text = st.text_area("Job Description", value="Senior AI Engineer Founding Team. Deep technical depth in modern ML systems embeddings, retrieval, ranking, LLMs, fine-tuning. Production experience with embeddings-based retrieval systems (sentence-transformers, OpenAI embeddings).", height=150)

if st.button("Rank Candidates"):
    if not os.path.exists("candidates.faiss") or not os.path.exists("metadata.parquet"):
        st.error("Error: Pre-computed FAISS index or metadata not found. Please run data_preprocessing.py first.")
    else:
        with st.spinner("Ranking candidates..."):
            # In a real sandbox, we would dynamically encode jd_text and run search.
            # Here we just call our ranker which uses the hardcoded JD core for simplicity,
            # or we could modify ranker.py to accept jd_text.
            # To keep it simple, we run the pre-configured ranker.
            output_file = "submission.csv"
            start_time = time.time()
            try:
                run_ranking("candidates.jsonl", output_file)
                elapsed = time.time() - start_time
                st.success(f"Ranking complete in {elapsed:.2f} seconds!")
                
                df_out = pd.read_csv(output_file)
                st.dataframe(df_out.head(100))
                
                csv = df_out.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Download Submission CSV",
                    data=csv,
                    file_name='submission.csv',
                    mime='text/csv',
                )
            except Exception as e:
                st.error(f"Error during ranking: {e}")
