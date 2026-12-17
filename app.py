
import asyncio
import threading
from uuid import uuid4

import streamlit as st

from learnmate_backend import (
    COURSE_TOPICS,
    DIFFICULTIES,
    StudentContext,
    SQLiteSession,
    learnmate_backend,
    submit_quiz_answer
)


# ==========================================================
# 1. Page configuration - Member 1
# ==========================================================

st.set_page_config(
    page_title="LearnMate AI",
    page_icon="📚",
    layout="centered"
)

st.title("LearnMate AI")

st.subheader(
    "Intelligent Teaching Assistant for Generative AI"
)

st.write(
    "Explore Generative AI concepts, ask questions, "
    "and test your knowledge with practice quizzes."
)


# ==========================================================
# 2. Student session management - Member 3
# ==========================================================

if "student_id" not in st.session_state:

    st.session_state.student_id = (
        f"student_{uuid4().hex}"
    )


if "conversation_id" not in st.session_state:

    st.session_state.conversation_id = (
        f"session_{uuid4().hex}"
    )


student_context = StudentContext(
    student_id=st.session_state.student_id
)


# Initialize application state

defaults = {
    "response": None,
    "quiz_submitted": False,
    "student_answers": [],
    "quiz_evaluations": [],
    "request_id": 0,
    "conversation_history": []
}

for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


# ==========================================================
# 3. Sidebar learning settings - Member 1
# ==========================================================

st.sidebar.header("Learning Settings")

topic = st.sidebar.selectbox(
    "Select a topic",
    COURSE_TOPICS
)

difficulty = st.sidebar.selectbox(
    "Select difficulty",
    [
        level.capitalize()
        for level in
        ["beginner", "intermediate", "advanced"]
        if level in DIFFICULTIES
    ]
)

mode = st.sidebar.radio(
    "Select learning mode",
    ["Explain", "Q&A", "Quiz"]
)

mode_mapping = {
    "Explain": "explain",
    "Q&A": "qa",
    "Quiz": "quiz"
}


# Quiz question count

num_questions = 3

if mode == "Quiz":

    num_questions = st.sidebar.slider(
        "Number of questions",
        min_value=1,
        max_value=5,
        value=3
    )


# Session information

st.sidebar.divider()

st.sidebar.caption(
    "Student session: "
    + st.session_state.student_id[-8:]
)


# Start a new conversation

if st.sidebar.button("New Conversation"):

    st.session_state.conversation_id = (
        f"session_{uuid4().hex}"
    )

    st.session_state.response = None
    st.session_state.quiz_submitted = False
    st.session_state.student_answers = []
    st.session_state.quiz_evaluations = []
    st.session_state.conversation_history = []
    st.session_state.request_id += 1

    st.rerun()


# ==========================================================
# 4. Async backend integration
# ==========================================================

@st.cache_resource
def get_backend_event_loop():

    loop = asyncio.new_event_loop()

    def run_loop():

        asyncio.set_event_loop(loop)

        loop.run_forever()

    thread = threading.Thread(
        target=run_loop,
        daemon=True
    )

    thread.start()

    return loop


async def request_backend(
    topic,
    difficulty,
    mode,
    question,
    num_questions,
    conversation_id,
    student_context
):

    session = SQLiteSession(
        conversation_id,
        "learnmate_sessions.db"
    )

    try:

        return await learnmate_backend(
            topic=topic,
            difficulty=difficulty,
            mode=mode,
            question=question,
            num_questions=num_questions,
            student_context=student_context,
            session=session
        )

    finally:

        session.close()


def run_backend_request(
    topic,
    difficulty,
    mode,
    question,
    num_questions
):

    loop = get_backend_event_loop()

    coroutine = request_backend(
        topic=topic,
        difficulty=difficulty,
        mode=mode,
        question=question,
        num_questions=num_questions,
        conversation_id=st.session_state.conversation_id,
        student_context=student_context
    )

    future = asyncio.run_coroutine_threadsafe(
        coroutine,
        loop
    )

    try:

        return future.result(timeout=90)

    except TimeoutError:

        future.cancel()

        raise

# ==========================================================
# 5. Student input - Member 1
# ==========================================================

st.header(topic)

st.write(f"Difficulty: {difficulty}")

st.write(f"Learning mode: {mode}")

question = ""

if mode == "Q&A":

    question = st.text_area(
        "Enter your question",
        placeholder=(
            "Ask a question about the selected topic..."
        )
    )


# ==========================================================
# 6. Generate backend response
# ==========================================================

if st.button("Generate", type="primary"):

    st.session_state.response = None
    st.session_state.quiz_submitted = False
    st.session_state.student_answers = []
    st.session_state.quiz_evaluations = []
    st.session_state.request_id += 1

    if mode == "Q&A" and not question.strip():

        st.warning("Please enter a question.")

    else:

        try:

            with st.spinner("Generating response..."):

                response = run_backend_request(
                    topic=topic,
                    difficulty=difficulty.lower(),
                    mode=mode_mapping[mode],
                    question=question,
                    num_questions=num_questions
                    )

                st.session_state.response = response

                if (
                    response["status"] == "success"
                    and response.get("answer")
                ):

                    st.session_state.conversation_history.append(
                        {
                            "topic": topic,
                            "question": (
                                question or f"Explain {topic}"
                            ),
                            "answer": response["answer"]
                        }
                    )

        except Exception:

            st.error(
                "Unable to generate a response. "
                "Please try again."
            )


# ==========================================================
# 7. Display backend response and guardrails - Member 4
# ==========================================================

response = st.session_state.response

if response:

    if response["status"] == "rejected":

        st.warning(response["message"])

    elif response["status"] == "error":

        st.error(response["message"])

    elif response["status"] == "success":

        st.divider()

        st.caption(
            f"Result: {response['topic']} | "
            f"{response['difficulty'].capitalize()} | "
            f"{response['mode'].upper()}"
        )


        # ==================================================
        # 8. Explain and Q&A modes
        # ==================================================

        if response["mode"] in ["explain", "qa"]:

            st.subheader("LearnMate AI Response")

            if response["answer"]:

                st.write(response["answer"])

            for evaluation in response.get(
                "evaluations", []
            ):

                if evaluation["is_correct"]:

                    st.success("Correct!")

                else:

                    st.error("Incorrect")

                st.write(
                    "Correct answer: "
                    + evaluation["correct_answer"]
                )

                st.write(evaluation["explanation"])


        # ==================================================
        # 9. Dynamic quiz interface - Member 1
        # ==================================================

        elif response["mode"] == "quiz":

            st.subheader("Practice Quiz")

            questions = response["questions"]

            if not questions:

                st.warning(
                    "No quiz questions were generated."
                )

            elif not st.session_state.quiz_submitted:

                student_answers = []

                with st.form(
                    key=(
                        f"quiz_form_"
                        f"{st.session_state.request_id}"
                    )
                ):

                    for i, q in enumerate(questions):

                        st.markdown(
                            f"**Question {i + 1}: "
                            f"{q['question']}**"
                        )

                        answer = st.radio(
                            "Select your answer",
                            options=q["options"],
                            index=None,
                            key=f"q_{st.session_state.request_id}_{i}"
                        )

                        selected_index = (
                            q["options"].index(answer)
                            if answer is not None
                            else None
                        )

                        student_answers.append(selected_index)

                    submitted = st.form_submit_button(
                        "Submit Quiz"
                    )


                # ==========================================
                # 10. Backend answer scoring - Member 3
                # ==========================================

                if submitted:

                    if None in student_answers:

                        st.warning(
                            "Please answer all questions."
                        )

                    else:

                        evaluations = []
                        evaluation_failed = False

                        for q, selected in zip(
                            questions,
                            student_answers
                        ):

                            result = submit_quiz_answer(
                                question_id=q["question_id"],
                                selected_option=selected,
                                student_context=student_context
                            )

                            if result["status"] != "success":

                                st.error(result["message"])

                                evaluation_failed = True

                                break

                            evaluations.append(
                                result["evaluation"]
                            )

                        if not evaluation_failed:

                            st.session_state.student_answers = (
                                student_answers
                            )

                            st.session_state.quiz_evaluations = (
                                evaluations
                            )

                            st.session_state.quiz_submitted = True

                            st.rerun()


            # ==============================================
            # 11. Display deterministic quiz results
            # ==============================================

            else:

                evaluations = (
                    st.session_state.quiz_evaluations
                )

                score = sum(
                    e["score"] for e in evaluations
                )

                max_score = sum(
                    e["max_score"] for e in evaluations
                )

                percentage = (
                    score / max_score * 100
                    if max_score else 0
                )

                st.metric(
                    "Quiz Score",
                    f"{score}/{max_score}"
                )

                st.progress(percentage / 100)

                st.write(
                    f"Percentage: {percentage:.1f}%"
                )

                st.subheader("Answer Review")

                labels = ["A", "B", "C", "D"]

                for i, (q, evaluation) in enumerate(
                    zip(questions, evaluations)
                ):

                    st.markdown(
                        f"**Question {i + 1}: "
                        f"{q['question']}**"
                    )

                    if evaluation["is_correct"]:

                        st.success("Correct!")

                    else:

                        st.error("Incorrect")

                    selected_index = labels.index(
                        evaluation["student_answer"]
                    )

                    correct_index = labels.index(
                        evaluation["correct_answer"]
                    )

                    st.write(
                        "Your answer: "
                        + q["options"][selected_index]
                    )

                    st.write(
                        "Correct answer: "
                        + q["options"][correct_index]
                    )

                    st.write(
                        "Explanation: "
                        + evaluation["explanation"]
                    )

                    st.divider()


        # ==================================================
        # 12. Display source references
        # ==================================================

        if response["sources"]:

            st.subheader("Source References")

            for source in response["sources"]:

                st.write(
                    f"- {source['source']} "
                    f"({source['source_id']})"
                )


# ==========================================================
# 13. Conversation history
# ==========================================================

if st.session_state.conversation_history:

    with st.expander("Conversation History"):

        for turn in st.session_state.conversation_history:

            st.markdown("**Student**")

            st.write(turn["question"])

            st.markdown("**LearnMate AI**")

            st.write(turn["answer"])

            st.divider()


# ==========================================================
# 14. Application footer - Member 1
# ==========================================================

st.divider()

st.caption("LearnMate AI | DADS 5250")

st.caption(
    "Development mode: Integrated backend with mock retrieval"
)
