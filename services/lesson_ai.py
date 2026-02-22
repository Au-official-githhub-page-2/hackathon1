# services/lesson_ai.py

from groq import Groq
from config import GROQ_API_KEY

client = Groq(api_key=GROQ_API_KEY)


# ============================================================
# STEP-BASED MICRO LESSON GENERATOR (STRICT FORMAT)
# ============================================================

def generate_lesson(topic, knowledge_profile, adhd_mode=False):
    """
    Generates strict mentor-style micro lesson.
    """

    try:

        system_prompt = """
You are a strict micro-learning AI mentor.
You MUST follow instructions exactly.
If you exceed 150 words, the response is INVALID.
Never produce long paragraphs.
Teach one concept only.
Always end with 1 MCQ.
Do NOT reveal answers.
"""

        user_prompt = f"""
Topic: {topic}

Student Profile:
{knowledge_profile}

ADHD Mode: {adhd_mode}

MANDATORY RULES:
- Maximum 150 words
- Teach ONLY one concept
- Maximum 3 short bullet teaching lines
- Conversational mentor tone
- Include exactly 1 MCQ
- 4 options labeled A, B, C, D
- No long paragraphs
- No extra explanation

FORMAT:

👨‍🏫 Step:
• Short line 1
• Short line 2

🎯 Quick Check:
Question?
A.
B.
C.
D.
"""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            temperature=0.3,
            max_tokens=200,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Lesson Generation Error: {str(e)}"


# ============================================================
# MCQ ANSWER EVALUATION (SHORT STRUCTURED)
# ============================================================

def evaluate_lesson_answers(topic, lesson_content, user_answers):
    """
    Evaluates user MCQ response.
    """

    try:

        system_prompt = """
You are an AI evaluation engine.
Return SHORT structured result only.
Maximum 100 words.
"""

        user_prompt = f"""
Topic: {topic}

Lesson:
{lesson_content}

User Answer:
{user_answers}

Evaluate:
- Score out of 100
- Weak concept (one line)
- Short feedback (2 lines max)

STRICT FORMAT:

Score: XX/100
Weak Concept:
Feedback:
"""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            temperature=0.2,
            max_tokens=150,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Evaluation Error: {str(e)}"


# ============================================================
# REINFORCEMENT AGENT (FOCUS ONLY ON WEAK AREA)
# ============================================================

def generate_reinforcement(topic, weak_concepts):
    """
    Generates strict reinforcement micro lesson.
    """

    try:

        system_prompt = """
You are a reinforcement micro-teaching agent.
Keep explanation short.
Maximum 120 words.
Teach only weak concept.
Include 1 MCQ.
"""

        user_prompt = f"""
Topic: {topic}

Weak Concept:
{weak_concepts}

FORMAT:

🔁 Reinforcement:
• Simple explanation (2 lines max)
• One quick example

🎯 Quick Check:
Question?
A.
B.
C.
D.
"""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            temperature=0.3,
            max_tokens=180,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Reinforcement Error: {str(e)}"


# ============================================================
# ADAPTIVE CHAT MENTOR RESPONSE
# ============================================================

def adaptive_chat_response(user_question, topic, mode, adhd_mode):
    """
    Strict mentor-style adaptive chat.
    """

    try:

        system_prompt = """
You are a strict interactive AI mentor for disabled learners.
Never give long paragraphs.
Never exceed 120 words.
Teach only one small concept.
Always end with 1 MCQ.
Never reveal answer.
If format breaks, response is invalid.
"""

        user_prompt = f"""
Topic: {topic}
User Question: {user_question}
Accessibility Mode: {mode}
ADHD Mode: {adhd_mode}

ADAPTATION RULES:

Normal:
- Friendly mentor tone

Blind:
- Very descriptive language

Deaf:
- Structured visually clean format

Speech Disability:
- Very simple short sentences

ADHD Mode:
- Energetic tone
- Encouraging
- Slight motivational tone

MANDATORY STRUCTURE:

👨‍🏫 Step:
• Teach concept (max 2 short lines)

🎯 Quick Check:
Question?
A.
B.
C.
D.

DO NOT ADD ANYTHING ELSE.
"""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            temperature=0.3,
            max_tokens=200,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Chat Error: {str(e)}"