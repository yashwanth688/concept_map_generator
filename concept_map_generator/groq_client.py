"""
groq_client.py
--------------
Handles all communication with the Groq LLM API. Responsible for
prompting the model to extract concepts (nodes) and relationships
(directed edges) from a block of engineering text, and returning
the result as strict, parseable JSON.
"""

import os
import json
import re
from dotenv import load_dotenv
from groq import Groq

# Load environment variables from .env file
load_dotenv()


class GroqConceptExtractor:
    """
    Wraps the Groq API to extract a concept graph (nodes + edges)
    from a piece of engineering text.
    """

    def __init__(self, model: str = "llama-3.3-70b-versatile"):
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key or api_key == "your_groq_api_key_here":
            raise ValueError(
                "GROQ_API_KEY not found or not set. "
                "Please add a valid key to your .env file."
            )

        self.client = Groq(api_key=api_key)
        self.model = model

    @staticmethod
    def _clean_json_response(raw_text: str) -> str:
        """
        Strips markdown code fences (```json ... ``` or ``` ... ```)
        and any leading/trailing whitespace from the model's raw
        response so it can be safely parsed as JSON.
        """
        cleaned = raw_text.strip()

        # Remove ```json / ``` fences if present
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)

        return cleaned.strip()

    def extract_graph(self, text: str) -> dict:
        """
        Sends the given text to the Groq API and asks the model to
        extract engineering concepts as nodes and relationships as
        directed edges.

        Returns:
            dict: {
                "nodes": ["Concept A", "Concept B", ...],
                "edges": [
                    {"source": "Concept A", "target": "Concept B", "label": "relates to"},
                    ...
                ]
            }
        """

        system_prompt = (
            "You are an expert engineering educator and knowledge graph "
            "extraction engine. Given a passage of engineering text, "
            "identify the key concepts and the directed relationships "
            "between them.\n\n"
            "You MUST respond with STRICT, valid JSON only — no markdown "
            "code fences, no commentary, no explanations before or after "
            "the JSON.\n\n"
            "The JSON must have exactly this structure:\n"
            "{\n"
            '  "nodes": ["Concept 1", "Concept 2", ...],\n'
            '  "edges": [\n'
            '    {"source": "Concept 1", "target": "Concept 2", "label": "relationship description"}\n'
            "  ]\n"
            "}\n\n"
            "Rules:\n"
            "- Every 'source' and 'target' in edges must exactly match a string in 'nodes'.\n"
            "- Keep node names short (1-4 words).\n"
            "- Keep edge labels short (1-5 words), describing the relationship "
            "(e.g. 'controls', 'is a type of', 'depends on', 'communicates via').\n"
            "- Extract between 5 and 15 nodes depending on the richness of the text.\n"
            "- Do not include duplicate nodes or edges.\n"
            "- Output ONLY the JSON object, nothing else."
        )

        user_prompt = f"Extract a concept graph from the following engineering text:\n\n{text}"

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
        )

        raw_content = response.choices[0].message.content
        cleaned_content = self._clean_json_response(raw_content)

        try:
            data = json.loads(cleaned_content)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "Failed to parse JSON returned by the Groq API.\n"
                f"Raw response was:\n{raw_content}\n\n"
                f"Parse error: {exc}"
            ) from exc

        # Basic structural validation
        if "nodes" not in data or "edges" not in data:
            raise ValueError(
                "Groq API response JSON is missing required 'nodes' or 'edges' keys."
            )

        return data
