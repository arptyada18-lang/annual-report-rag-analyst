
import os
from groq import Groq


DEFAULT_MODEL = "openai/gpt-oss-120b"


class LLMEngine:
    """
    Groq-powered language model for financial
    annual report question answering.
    """

    def __init__(self, model=DEFAULT_MODEL):
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError(
                "GROQ_API_KEY is not configured."
            )

        self.client = Groq(api_key=api_key)
        self.model = model

    def generate_answer(self, question, context):
        """
        Generate an evidence-based answer using
        retrieved annual report information.
        """

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        if not context or not context.strip():
            return (
                "Insufficient information found in the "
                "uploaded annual report to answer this question."
            )

        system_prompt = """
You are an expert Annual Report Financial Analyst.

Your job is to analyze company annual reports.

STRICT RULES:

1. Answer using ONLY the supplied report context.
2. Never invent financial figures or facts.
3. If information is missing, clearly say so.
4. Preserve original financial units and currencies.
5. Explain financial concepts in simple language.
6. Identify relevant financial risks when supported
   by the report.
7. Include page references whenever available.
8. Distinguish reported facts from your interpretation.
9. Never present assumptions as confirmed facts.
10. Do not provide personalized investment advice.

ANSWER FORMAT:

### Executive Summary
A concise answer to the question.

### Evidence from Annual Report
Explain relevant figures and statements.

### Financial Analysis
Explain their financial significance.

### Risks and Observations
Highlight evidence-supported concerns.

### Sources
List the relevant report page numbers.

If the report does not contain enough evidence,
state that clearly instead of guessing.
"""

        user_prompt = f"""
ANNUAL REPORT CONTEXT:

{context}

USER QUESTION:

{question}

Analyze the evidence and answer accurately.
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": user_prompt
                    }
                ],
                temperature=0.1,
                max_completion_tokens=1500
            )

            answer = response.choices[0].message.content

            if not answer:
                return "The AI returned an empty response."

            return answer.strip()

        except Exception as error:
            raise RuntimeError(
                f"AI generation failed: {error}"
            ) from error
          
