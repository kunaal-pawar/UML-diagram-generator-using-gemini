import json
import logging
import os
import time
from typing import List, Dict, Any, Optional
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

class LLMParserService:
    """Parses software requirements into structured UMLContext data using Google Gemini API."""

    def __init__(self):
        pass

    def parse(self, text: str, api_key: str = None) -> Dict[str, Any]:
        """
        Calls Gemini to extract the UML data from the text.
        Returns a dict matching the structure needed to build UMLContext.
        """
        resolved_api_key = api_key or os.environ.get("GEMINI_API_KEY")
        if not resolved_api_key:
            raise ValueError("Google Gemini API key is missing. Please provide it in the UI or set GEMINI_API_KEY env var.")

        client = genai.Client(api_key=resolved_api_key)

        prompt = f"""
You are an expert software architect. Analyze the following software requirements text and extract all relevant entities to model a comprehensive UML system.

Requirements:
\"\"\"
{text}
\"\"\"

CRITICAL INSTRUCTIONS:
1. You MUST return ONLY valid JSON. Do not include markdown code blocks.
2. If the text does not contain enough information, you MUST INFER and INVENT reasonable entities, relationships, state transitions, messages, and flow steps. 
3. ALL ARRAYS MUST HAVE AT LEAST ONE ITEM. Do not return empty arrays.

Your JSON output MUST exactly match this structure:
{{
  "system_name": "Name of System",
  "classes": [
    {{
      "name": "User",
      "attributes": [{{"name": "id", "type": "int", "visibility": "-"}}],
      "methods": [{{"name": "login", "params": [], "return_type": "void", "visibility": "+"}}],
      "stereotype": "",
      "confidence": 1.0
    }}
  ],
  "relationships": [
    {{
      "source": "User",
      "target": "Product",
      "rel_type": "association",
      "label": "manages",
      "multiplicity_src": "1",
      "multiplicity_tgt": "*",
      "confidence": 1.0
    }}
  ],
  "actors": [
    {{
      "name": "Customer",
      "use_cases": ["Login", "View Items"],
      "is_primary": true,
      "confidence": 1.0
    }}
  ],
  "flow_steps": [
    {{
      "action": "Start Process",
      "step_type": "start",
      "condition": "",
      "yes_branch": [],
      "no_branch": []
    }}
  ],
  "messages": [
    {{
      "sender": "User",
      "receiver": "System",
      "content": "login()",
      "msg_type": "sync",
      "order": 1
    }}
  ],
  "state_transitions": [
    {{
      "from_state": "Pending",
      "to_state": "Active",
      "trigger": "Verify Email",
      "guard": ""
    }}
  ]
}}
"""

        logger.info("Calling Gemini API for requirement parsing...")
        
        # Retry logic with exponential backoff
        max_retries = 3
        base_delay = 1
        
        for attempt in range(max_retries):
            try:
                response = client.models.generate_content(
                    model='gemini-3-flash-preview',
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.4
                    )
                )
                
                raw_text = response.text
                # Clean markdown codeblocks if they sneak in
                if raw_text.startswith("```json"):
                    raw_text = raw_text.replace("```json\n", "").replace("```", "")
                if raw_text.startswith("```"):
                    raw_text = raw_text.replace("```\n", "").replace("```", "")
                    
                logger.info(f"Raw Gemini response: {raw_text[:200]}...")
                data = json.loads(raw_text)
                logger.info("Successfully extracted structured UML data from Gemini.")
                return data
                
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
                
                if attempt == max_retries - 1:
                    # Last attempt failed, raise the exception
                    logger.error(f"Error calling Gemini API after {max_retries} attempts: {e}", exc_info=True)
                    raise e
                
                # Calculate delay with exponential backoff
                delay = base_delay * (2 ** attempt)
                logger.info(f"Retrying in {delay} seconds...")
                time.sleep(delay)
