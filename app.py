import streamlit as st
from services.stt_service import speech_to_text
from services.analytical_ai import analyze_user, evaluate_diagnostic
from services.lesson_ai import (
    generate_lesson,
    evaluate_lesson_answers,
    generate_reinforcement,
    adaptive_chat_response
)
from services.tts_service import groq_tts
import io
import re
from datetime import datetime

# ---------------- PAGE CONFIG ---------------- #
st.set_page_config(page_title="Adaptive Micro Learning AI")

# ---------------- SESSION STATE INITIALIZATION ---------------- #

defaults = {
    "topic": "",
    "mode": "Normal",
    "chat_history": [],
    "knowledge_level": None,
    "diagnostic_mode": False,
    "diagnostic_questions": None,
    "lesson_content": None,
    "lesson_mode": False,
    "messages": [],
    "scores": [],
    "xp": 0,
    "streak": 0,
    "last_active_day": None,
    "capability_history": [],
    "difficulty_level": "Beginner",
    "awaiting_answer": False,

    # Accessibility Settings
    "font_size": 18,
    "line_spacing": 1.6,
    "high_contrast": False,
    "dark_mode": False,
    "dyslexia_font": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

st.title("🧠 Adaptive Micro Lesson Generator")

# ---------------- ACCESSIBILITY PANEL ---------------- #

st.subheader("♿ Accessibility Control Panel")

col1, col2 = st.columns(2)

with col1:
    st.session_state["font_size"] = st.slider(
        "Font Size", 14, 40, st.session_state["font_size"]
    )
    st.session_state["line_spacing"] = st.slider(
        "Line Spacing", 1.0, 3.0, st.session_state["line_spacing"]
    )

with col2:
    st.session_state["dyslexia_font"] = st.toggle("Dyslexia-Friendly Font")
    st.session_state["high_contrast"] = st.toggle("High Contrast Mode")
    st.session_state["dark_mode"] = st.toggle("Dark Mode")

# ---------------- GLOBAL CSS ENGINE ---------------- #

font_family = "'OpenDyslexic', sans-serif" if st.session_state["dyslexia_font"] else "inherit"
background_color = "#000000" if st.session_state["dark_mode"] else "#ffffff"
text_color = "#ffffff" if st.session_state["dark_mode"] else "#000000"

if st.session_state["high_contrast"]:
    background_color = "#000000"
    text_color = "#ffff00"

st.markdown(
    f"""
    <style>
    @import url('https://fonts.cdnfonts.com/css/opendyslexic');

    html, body, [class*="css"] {{
        font-size: {st.session_state["font_size"]}px !important;
        line-height: {st.session_state["line_spacing"]} !important;
        font-family: {font_family} !important;
        background-color: {background_color} !important;
        color: {text_color} !important;
    }}

    .adhd-focus {{
        animation: zoomPulse 1.5s infinite alternate;
    }}

    @keyframes zoomPulse {{
        from {{ transform: scale(1); }}
        to {{ transform: scale(1.02); }}
    }}

    button:hover {{
        transform: scale(1.05);
        transition: 0.2s ease-in-out;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# ---------------- USER SETTINGS ---------------- #

mode = st.selectbox(
    "Select Accessibility Mode",
    ["Normal", "Blind", "Deaf", "Speech Disability", "ADHD Focus"]
)

adhd_mode = mode == "ADHD Focus"
topic_input = st.text_input("Enter Topic")

# ---------------- SPEECH INPUT ---------------- #

st.subheader("🎤 Optional: Speak Instead of Typing")
audio_input = st.file_uploader("Upload Audio (.wav or .mp3)", type=["wav", "mp3"])

if audio_input:
    with st.spinner("Transcribing audio..."):
        transcribed_text = speech_to_text(audio_input)
        st.session_state["topic"] = transcribed_text
        st.success("Transcription Complete!")
        st.write("📝 Transcribed Text:", transcribed_text)

# ---------------- START LEARNING ---------------- #

if st.button("Start Learning"):

    selected_topic = topic_input if topic_input else st.session_state["topic"]
    st.session_state["topic"] = selected_topic
    st.session_state["mode"] = mode

    with st.spinner("Analyzing your knowledge level..."):
        result = analyze_user(selected_topic, st.session_state["chat_history"])

    if result["type"] == "diagnostic":
        st.session_state["diagnostic_mode"] = True
        st.session_state["diagnostic_questions"] = result["content"]
        st.write("### 🧠 Diagnostic Questions")
        st.write(result["content"])

    elif result["type"] == "analysis":
        st.session_state["knowledge_level"] = result["content"]
        st.session_state["lesson_mode"] = True
        st.write("### 📊 Your Learning Profile")
        st.write(result["content"])

    else:
        st.error(result["content"])

# ---------------- DIAGNOSTIC ANSWERS ---------------- #

if st.session_state["diagnostic_mode"]:

    st.subheader("✍️ Answer Diagnostic Questions")
    user_answers = st.text_area("Write your answers clearly:", height=200)

    if st.button("Submit Diagnostic Answers"):

        evaluation = evaluate_diagnostic(
            st.session_state["topic"],
            st.session_state["diagnostic_questions"],
            user_answers
        )

        st.session_state["knowledge_level"] = evaluation
        st.session_state["diagnostic_mode"] = False
        st.session_state["lesson_mode"] = True

        st.write("### 📊 Your Learning Profile")
        st.write(evaluation)

# ---------------- LESSON GENERATION ---------------- #

if st.session_state["lesson_mode"]:

    if st.button("Generate Micro Lesson"):

        enhanced_profile = f"""
        {st.session_state["knowledge_level"]}
        Current Difficulty Level: {st.session_state["difficulty_level"]}
        """

        lesson = generate_lesson(
            st.session_state["topic"],
            enhanced_profile,
            adhd_mode
        )

        st.session_state["lesson_content"] = lesson
        st.session_state["awaiting_answer"] = True

        css_class = "adhd-focus" if adhd_mode else ""
        st.markdown(f"<div class='{css_class}'>{lesson}</div>", unsafe_allow_html=True)

# ---------------- CHAT SYSTEM ---------------- #

st.divider()
st.subheader("💬 Learning Chat")

for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_input = st.chat_input("Type your message here...")

if user_input:

    st.session_state["messages"].append({
        "role": "user",
        "content": user_input
    })

    # LESSON ANSWER MODE
    if st.session_state["lesson_content"] and st.session_state["awaiting_answer"]:

        evaluation_result = evaluate_lesson_answers(
            st.session_state["topic"],
            st.session_state["lesson_content"],
            user_input
        )

        st.session_state["messages"].append({
            "role": "assistant",
            "content": evaluation_result
        })

        score_match = re.search(r'Score:\s*(\d+)', evaluation_result)
        score = int(score_match.group(1)) if score_match else 50

        st.session_state["scores"].append(score)
        st.session_state["xp"] += score // 5

        today = datetime.now().date()
        if st.session_state["last_active_day"] != today:
            st.session_state["streak"] += 1
            st.session_state["last_active_day"] = today

        if score < 50:
            capability = "Beginner"
        elif score < 80:
            capability = "Intermediate"
        else:
            capability = "Advanced"

        st.session_state["capability_history"].append(capability)
        st.session_state["difficulty_level"] = capability

        if "weak concepts" in evaluation_result.lower() and "none" not in evaluation_result.lower():
            reinforcement = generate_reinforcement(
                st.session_state["topic"],
                evaluation_result
            )
            st.session_state["messages"].append({
                "role": "assistant",
                "content": reinforcement
            })

        st.session_state["awaiting_answer"] = False

    else:

        ai_response = adaptive_chat_response(
            user_input,
            st.session_state["topic"],
            mode,
            adhd_mode
        )

        st.session_state["messages"].append({
            "role": "assistant",
            "content": ai_response
        })

        if mode == "Blind":
            try:
                audio_bytes = groq_tts(ai_response)
                st.audio(io.BytesIO(audio_bytes), format="audio/wav")
            except:
                st.warning("TTS temporarily unavailable.")

    st.rerun()

# ---------------- DASHBOARD ---------------- #

st.divider()
st.subheader("📊 Performance Dashboard")

col1, col2, col3 = st.columns(3)
col1.metric("🏆 XP", st.session_state["xp"])
col2.metric("🔥 Streak", st.session_state["streak"])
col3.metric("📚 Difficulty", st.session_state["difficulty_level"])

if st.session_state["scores"]:
    st.line_chart(st.session_state["scores"])

if st.session_state["capability_history"]:
    st.write("📈 Capability Evolution:")
    st.write(" → ".join(st.session_state["capability_history"]))