import os
from openai import AsyncOpenAI
from dotenv import load_dotenv

# Load environment variables (like OPENAI_API_KEY)
load_dotenv()

# Initialize the modern async OpenAI client
client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

async def query_llm(question: str, resume: str, history_context: str = "") -> str:
    """
    Sends the detected question, candidate resume, and conversation history
    to the LLM and returns the generated answer.
    """
    system_prompt = (
        "You are an AI assistant helping a job candidate during an interview. "
        "Provide a concise, professional, and directly relevant answer to the interviewer's question "
        "as if you are the candidate. Use the candidate's resume for context if applicable.\n\n"
        f"Candidate Resume:\n{resume}"
    )

    user_prompt = ""
    if history_context:
        user_prompt += f"Recent Conversation Context:\n{history_context}\n"
    user_prompt += f"Interviewer: {question}\nCandidate:"

    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=250,
            temperature=0.7
        )
        answer = response.choices[0].message.content.strip()
        return answer
    except Exception as e:
        print(f"Error querying LLM: {e}")
        return "I'm sorry, I encountered an error generating an answer."
