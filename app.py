import os
from flask import Flask, request, jsonify
from flask_cors import CORS  # Required if frontend is on a different port/domain
from gemini_client import analyze_transcript

app = Flask(__name__)
# Initialize Cross-Origin Resource Sharing configuration
# In production environment, restrict to specific domain URLs
CORS(app) 

@app.route("/", methods=["GET"])
def status_check():
    return jsonify({"status": "operational", "service": "AI-Powered Content Analysis Engine"})

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.json
    
    # Validate incoming request payload structure
    if not data or "transcript" not in data:
        return jsonify({"error": "Required 'transcript' parameter not found"}), 400

    transcript = data.get("transcript")
    
    # Input length validation to optimize API usage
    if len(transcript.strip()) < 10:
        return jsonify({"error": "Input text must be at least 10 characters long"}), 400

    result = analyze_transcript(transcript)
    return jsonify(result)

if __name__ == "__main__":
    # Retrieve server port from environment variables (Render/Heroku/Railway)
    # Falls back to 10000 for development purposes
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)