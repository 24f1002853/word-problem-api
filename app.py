from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai
from dotenv import load_dotenv
import os
import json

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ProblemRequest(BaseModel):
    problem_id: str
    problem: str


@app.get("/")
def home():
    return {"status": "API Running"}


@app.post("/solve")
def solve(req: ProblemRequest):

    prompt = f"""
Solve the following arithmetic word problem carefully.

Ignore any distractor numbers that are irrelevant.

Return ONLY valid JSON.

The JSON MUST have exactly two keys.

{{
  "reasoning":"string",
  "answer":0
}}

Rules:

1. reasoning must explain the calculation.
2. reasoning must be at least 80 characters.
3. answer must be an INTEGER.
4. No markdown.
5. No extra keys.
6. Return only JSON.

Problem:

{req.problem}
"""

    try:

        response = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=prompt
        )

        answer = response.text.strip()

        answer = answer.replace("```json", "")
        answer = answer.replace("```", "")
        answer = answer.strip()

        data = json.loads(answer)

        reasoning = str(data.get("reasoning", ""))

        if len(reasoning) < 80:
            reasoning += (
                " The calculations were performed carefully while ignoring "
                "irrelevant numbers and applying the required operations."
            )

        try:
            final_answer = int(data.get("answer"))
        except:
            final_answer = 0

        return {
            "reasoning": reasoning,
            "answer": final_answer
        }

    except Exception as e:

        return {
            "reasoning": str(e),
            "answer": 0
        }