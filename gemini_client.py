import google.generativeai as genai
import os
import json
import logging

# Setup logging system for error tracking and debugging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_model():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        logger.error("GEMINI_API_KEY is missing")
        raise RuntimeError("GEMINI_API_KEY missing")

    genai.configure(api_key=api_key)

    # Model generation parameters
    generation_config = {
        "temperature": 0.7,
        "response_mime_type": "application/json",
    }
    
    model_name = "gemini-2.5-flash"  # Latest Gemini API model

    logger.info(f"Initializing Gemini Model: {model_name}")
    
    return genai.GenerativeModel(
        model_name=model_name,
        generation_config=generation_config,
    )

# Initialize model once to avoid overhead on every request
model = get_model()

def analyze_transcript(transcript: str) -> dict:
    prompt = f"""
    You are a highly skilled content analyzer and information extractor.
    Carefully examine the provided text and identify all critical information.
    
    Return response as a structured JSON object containing these exact fields:
    - title (string): A meaningful headline describing the main topic.
    - summary (string): A comprehensive overview of the entire discussion.
    - action_items (list of strings): Clear and specific tasks that need to be completed.
    - key_points (list of strings): The most significant and noteworthy observations.
    - summary legth should be around 100 words.
    Content to analyze:
    {transcript}
    """

    try:
        response = model.generate_content(prompt)
        
        # Extract and parse the JSON response from the model output
        return json.loads(response.text)

    except json.JSONDecodeError as e:
        logger.error(f"JSON Decode Error: {e}. Raw response: {response.text}")
        # Fallback if model hallucinates non-JSON
        return {
            "title": "Error Parsing Result",
            "summary": "The model returned a response that could not be parsed as JSON.",
            "raw_response": response.text,
            "action_items": [],
            "key_points": []
        }
    except Exception as e:
        logger.error(f"Gemini API Error: {e}")
        return {
            "title": "Service Error",
            "summary": "An internal error occurred while processing the transcript.",
            "action_items": [],
            "key_points": []
        }
