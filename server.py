from flask import Flask, send_from_directory, jsonify
import pandas as pd
import time
import os
os.environ.pop('FLASK_DEBUG', None)
os.environ.pop('FLASK_ENV', None)
from ranker import run_ranking, init_ranker

app = Flask(__name__, static_folder='static')
app.config['DEBUG'] = False

print("Pre-loading data for flawless and instantaneous API requests...")
preloaded_globals = init_ranker()

@app.route('/')
def serve_index():
    return send_from_directory('static', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('static', path)

@app.route('/api/rank', methods=['POST'])
def api_rank():
    if not os.path.exists("candidates.faiss") or not os.path.exists("metadata.parquet"):
        return jsonify({"error": "Pre-computed FAISS index or metadata not found. Run data_preprocessing.py first."}), 400
    
    output_file = "submission.csv"
    start_time = time.time()
    try:
        run_ranking("candidates.jsonl", output_file, preloaded=preloaded_globals)
        elapsed = time.time() - start_time
        
        # Read the generated CSV to return as JSON for the frontend to render the table
        df_out = pd.read_csv(output_file)
        results = df_out.head(100).to_dict(orient='records')
        
        return jsonify({
            "message": f"Ranking complete in {elapsed:.2f} seconds!",
            "results": results
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/download', methods=['GET'])
def download_csv():
    output_file = "submission.csv"
    if not os.path.exists(output_file):
        return jsonify({"error": "Submission file not found. Rank candidates first."}), 404
    return send_from_directory('.', output_file, as_attachment=True)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"🚀 Starting India Runs Custom Backend Server on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)
