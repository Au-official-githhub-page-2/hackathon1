# services/analytical_ai.py

from groq import Groq
from config import GROQ_API_KEY

client = Groq(api_key=GROQ_API_KEY)

def analyze_user(topic, chat_history):
    """
    Analyzes user knowledge level.
    If no history → generate diagnostic questions.
    If history exists → estimate knowledge level.
    """

    try:
        if not chat_history:
            # New user → Ask diagnostic questions
            prompt = f"""
            The user wants to learn: {topic}.

            Ask 3 short diagnostic questions to assess their current knowledge level.
            Keep questions clear and short.
            """

            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}]
            )

            return {
                "type": "diagnostic",
                "content": response.choices[0].message.content
            }

        else:
            # Existing user → Analyze knowledge
            history_text = "\n".join(chat_history)

            prompt = f"""
            Based on the following conversation history:
            {history_text}

            Determine:
            1. Knowledge level (Beginner/Intermediate/Advanced)
            2. Weak areas
            3. Learning speed (Slow/Medium/Fast)

            Return result clearly structured.
            """

            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}]
            )

            return {
                "type": "analysis",
                "content": response.choices[0].message.content
            }

    except Exception as e:
        return {"type": "error", "content": str(e)}
    
def evaluate_diagnostic(topic, questions, user_answers):
    """
    Evaluates user answers to diagnostic questions
    """

    try:
        prompt = f"""
        Topic: {topic}

        Diagnostic Questions:
        {questions}

        User Answers:
        {user_answers}

        Evaluate the user's knowledge level:
        - Beginner
        - Intermediate
        - Advanced

        Also identify weak areas.

        Return:
        1. Knowledge level
        2. Weak areas
        3. Short reasoning
        """

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}]
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Evaluation Error: {str(e)}"