import streamlit as st
from groq import Groq
import os
from dotenv import load_dotenv
import json

# Load API key
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL = "llama-3.3-70b-versatile"

# Simple company question bank (simulated RAG)
QUESTION_BANK = {
    "Google": {
        "HR": [
            "Tell me about a time you showed leadership.",
            "How do you handle team conflicts?",
            "Why do you want to join Google?"
        ],
        "Technical": [
            "Explain how a hash map works.",
            "What is time complexity of binary search?",
            "Explain REST API."
        ]
    },
    "Amazon": {
        "HR": [
            "Tell me about a time you took ownership.",
            "Describe a failure and what you learned.",
            "How do you handle deadlines?"
        ],
        "Technical": [
            "Explain OOP principles.",
            "What is difference between list and tuple in Python?",
            "Explain database indexing."
        ]
    }
}


def evaluate_answer(question, answer):
    prompt = f"""
You are a strict professional interviewer.

Question: {question}
Candidate Answer: {answer}

Evaluate on:
1. Technical Accuracy (0-10)
2. Communication (0-10)
3. Confidence (0-10)
4. Company Fit (0-10)

Return ONLY valid JSON like this:
{{
  "technical": number,
  "communication": number,
  "confidence": number,
  "company_fit": number,
  "feedback": "short explanation"
}}
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    return response.choices[0].message.content


# ---------------- STREAMLIT UI ---------------- #

st.title("🎯 HireReady - Mock Interview (Simple Version)")

company = st.selectbox("Select Company", ["Google", "Amazon"])
round_type = st.selectbox("Select Round", ["HR", "Technical"])

if "question_index" not in st.session_state:
    st.session_state.question_index = 0
    st.session_state.scores = []

if st.button("Start Interview"):
    st.session_state.question_index = 0
    st.session_state.scores = []
    st.success("Interview Started!")

# Show questions
if st.session_state.question_index < 3:

    question = QUESTION_BANK[company][round_type][st.session_state.question_index]
    st.subheader(f"Question {st.session_state.question_index + 1}")
    st.write(question)

    answer = st.text_area("Your Answer")

    if st.button("Submit Answer"):

        with st.spinner("Evaluating..."):
            result = evaluate_answer(question, answer)

        try:
            # Clean possible markdown formatting
            cleaned = result.strip().replace("```json", "").replace("```", "")
            parsed = json.loads(cleaned)

            st.session_state.scores.append(parsed)

            st.subheader("📊 Evaluation Result")

            st.write(f"**Technical:** {parsed['technical']}/10")
            st.write(f"**Communication:** {parsed['communication']}/10")
            st.write(f"**Confidence:** {parsed['confidence']}/10")
            st.write(f"**Company Fit:** {parsed['company_fit']}/10")

            st.subheader("📝 Feedback")
            st.write(parsed["feedback"])

            st.session_state.question_index += 1

            st.success("Answer evaluated. Click Submit for next question.")

        except Exception as e:
            st.error("Model returned invalid format. Try again.")
            st.write(result)


# After 3 questions → Show Scorecard
if st.session_state.question_index >= 3:

    st.subheader("📊 Final Scorecard")

    total = {
        "technical": 0,
        "communication": 0,
        "confidence": 0,
        "company_fit": 0
    }

    for score in st.session_state.scores:
        for key in total:
            total[key] += score[key]

    for key in total:
        total[key] = round(total[key] / 3, 1)

    st.json(total)

    st.subheader("📝 Overall Feedback")
    for s in st.session_state.scores:
        st.write("-", s["feedback"])