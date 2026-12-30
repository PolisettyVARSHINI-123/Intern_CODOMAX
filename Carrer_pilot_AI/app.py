import os
import tempfile
import streamlit as st

from src.llm import generate_response
from src.prompts import (
    CAREER_CHAT_PROMPT,
    INTERVIEW_PROMPT,
    MOCK_INTERVIEW_PROMPT,
)
from src.resume_analyzer import (
    extract_pdf_text,
    analyze_resume,
)
from src.rag import (
    ingest_pdf,
    answer_from_documents,
)
from src.agent import run_agent


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="CareerPilot AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: #11121A;
        color: #F5F4FA;
    }

    [data-testid="stSidebar"] {
        background: #191A25;
        border-right: 1px solid #302B40;
    }

    [data-testid="stSidebar"] .block-container {
        padding-top: 2rem;
    }

    h1, h2, h3 {
        color: #F5F4FA !important;
        font-weight: 700 !important;
    }

    p, label, .stMarkdown {
        color: #D8D4E5;
    }

    .main-header {
        font-size: 34px;
        font-weight: 800;
        color: #FFFFFF;
        margin-bottom: 5px;
    }

    .sub-header {
        color: #AAA4BC;
        font-size: 15px;
        margin-bottom: 28px;
    }

    .hero-card {
        background: linear-gradient(135deg, #29213F, #1C1B2B);
        border: 1px solid #51416F;
        border-radius: 18px;
        padding: 28px;
        margin-bottom: 25px;
    }

    .hero-card h2 {
        color: #FFFFFF !important;
        margin-bottom: 8px;
    }

    .hero-card p {
        color: #C5BCD9;
        margin-bottom: 0;
    }

    .feature-card {
        background: #191A25;
        border: 1px solid #343044;
        border-radius: 15px;
        padding: 20px;
        min-height: 145px;
        margin-bottom: 15px;
    }

    .feature-card h4 {
        color: #D9C8FF;
        margin-bottom: 8px;
        font-size: 17px;
    }

    .feature-card p {
        color: #AAA4BC;
        font-size: 13px;
    }

    .section-label {
        color: #B69AFF;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.5px;
        margin-bottom: 8px;
    }

    .stButton > button {
        background: linear-gradient(135deg, #8B5CF6, #7042D8);
        color: white;
        border: none;
        border-radius: 9px;
        padding: 10px 20px;
        font-weight: 600;
        transition: 0.2s;
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, #A78BFA, #8B5CF6);
        color: white;
        border: none;
    }

    .stTextInput input,
    .stTextArea textarea {
        background: #191A25 !important;
        color: #FFFFFF !important;
        border: 1px solid #403951 !important;
        border-radius: 9px !important;
    }

    [data-testid="stFileUploader"] {
        background: #191A25;
        border: 1px dashed #7257A8;
        border-radius: 12px;
        padding: 15px;
    }

    [data-testid="stAlert"] {
        border-radius: 10px;
    }

    hr {
        border-color: #343044;
    }

    footer {
        visibility: hidden;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# SESSION STATE
# =========================================================

if "career_messages" not in st.session_state:
    st.session_state.career_messages = []

if "mock_messages" not in st.session_state:
    st.session_state.mock_messages = []

if "document_ready" not in st.session_state:
    st.session_state.document_ready = False

if "resume_result" not in st.session_state:
    st.session_state.resume_result = None


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def save_uploaded_pdf(uploaded_file):
    """Save an uploaded PDF temporarily and return its path."""

    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".pdf"
    ) as temp_file:
        temp_file.write(uploaded_file.getvalue())
        return temp_file.name


def show_page_header(title, description):
    st.markdown(
        f"""
        <div class="main-header">{title}</div>
        <div class="sub-header">{description}</div>
        """,
        unsafe_allow_html=True,
    )


def display_result(result):
    """Display text or structured results."""

    if isinstance(result, (dict, list)):
        st.json(result)
    else:
        st.markdown(str(result))


# =========================================================
# SIDEBAR NAVIGATION - CAREERPILOT AI
# =========================================================

with st.sidebar:

    # BRANDING
    st.markdown(
        """
        <div style="padding:10px 0 20px 0;">
            <span style="font-size:30px;">🚀</span>
            <span style="
                font-size:24px;
                font-weight:800;
                color:#FFFFFF;
                margin-left:8px;">
                CareerPilot AI
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.caption("YOUR PERSONAL AI CAREER ASSISTANT")

    st.divider()

with st.sidebar:

    # Navigation
    st.markdown("### CareerPilot AI")

    page = st.radio(
        "NAVIGATION",
        [
            "Career Chat",
            "Resume Analyzer",
            "Document Assistant",
            "Job Search",
            "Interview Preparation",
            "AI Mock Interview",
        ],
        label_visibility="collapsed"
    )

    st.divider()

# TECHNOLOGY
    st.markdown("#### TECHNOLOGY")

    st.markdown("""
    <div style="
        background:linear-gradient(145deg,#29243D,#211F30);
        border:1px solid #51416F;
        padding:16px;
        border-radius:12px;
        line-height:2.8;">
<div>
<span style="color:#B69AFF;">●</span>
<span style="color:#F0EAFB;font-weight:500;">Gemini LLM</span>
</div>

<div>
    <span style="color:#B69AFF;">●</span>
    <span style="color:#F0EAFB;font-weight:500;">RAG + ChromaDB</span>
</div>

<div>
    <span style="color:#B69AFF;">●</span>
    <span style="color:#F0EAFB;font-weight:500;">AI Agents + Tools</span>
</div>


    """, unsafe_allow_html=True)

    st.divider()

    # FOOTER
    st.markdown("""
    <div style="
        padding-top:15px;
        color:#9691A9;
        font-size:12px;
        line-height:1.8;">
    <b style="color:#C4AEF5;">CareerPilot AI</b>
<br>
Built with Python, Gemini, RAG and AI Agents.

<br><br>

<span style="color:#777187;">© 2026 CareerPilot AI</span>


    """, unsafe_allow_html=True)

    st.divider()

# MAIN CONTENT — outside the sidebar
if page == "Career Chat":
    st.title("Career Chat")
# =========================================================
# 1. CAREER CHAT
# =========================================================

if page == "Career Chat":

    show_page_header(
        "💬 Career Chat",
        "Your personal AI assistant for career guidance and professional growth.",
    )

    st.markdown(
        """
        <div class="hero-card">
            <h2>Let's plan your next career move.</h2>
            <p>
                Ask questions about career paths, skills, learning roadmaps,
                technology trends and professional development.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for message in st.session_state.career_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_input = st.chat_input(
        "Ask anything about your career..."
    )

    if user_input:

        st.session_state.career_messages.append(
            {
                "role": "user",
                "content": user_input,
            }
        )

        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):

            with st.spinner("CareerPilot is thinking..."):

                try:
                    conversation = "\n".join(
                        [
                            f'{msg["role"]}: {msg["content"]}'
                            for msg in st.session_state.career_messages
                        ]
                    )

                    response = generate_response(
                        conversation,
                        system_instruction=CAREER_CHAT_PROMPT,
                    )

                    st.markdown(str(response))

                    st.session_state.career_messages.append(
                        {
                            "role": "assistant",
                            "content": str(response),
                        }
                    )

                except Exception as error:
                    st.error(
                        f"Unable to generate response: {error}"
                    )

    if st.button("Clear Chat"):
        st.session_state.career_messages = []
        st.rerun()


# =========================================================
# 2. RESUME ANALYZER
# =========================================================

elif page == "Resume Analyzer":

    show_page_header(
        "📄 Resume Analyzer",
        "Analyze your resume and identify opportunities to improve it.",
    )

    st.markdown(
        """
        <div class="hero-card">
            <h2>Make your resume stand out.</h2>
            <p>
                Upload your PDF resume to receive AI-powered feedback
                and suggestions for improvement.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded_resume = st.file_uploader(
        "Upload your resume",
        type=["pdf"],
        key="resume_upload",
    )

    if uploaded_resume:

        if st.button("Analyze My Resume"):

            temp_path = None

            try:
                with st.spinner("Analyzing your resume..."):

                    temp_path = save_uploaded_pdf(uploaded_resume)

                    resume_text = extract_pdf_text(temp_path)

                    if not resume_text or not str(resume_text).strip():
                        st.error(
                            "Could not extract text from this PDF."
                        )
                    else:
                        result = analyze_resume(resume_text)

                        st.session_state.resume_result = result

                        st.success(
                            "Resume analysis completed!"
                        )

            except Exception as error:
                st.error(
                    f"Resume analysis failed: {error}"
                )

            finally:
                if temp_path and os.path.exists(temp_path):
                    os.remove(temp_path)

    if st.session_state.resume_result is not None:

        st.divider()
        st.subheader("Your Resume Analysis")

        display_result(st.session_state.resume_result)


# =========================================================
# 3. DOCUMENT ASSISTANT
# =========================================================

elif page == "Document Assistant":

    show_page_header(
        "📚 Document Assistant",
        "Upload a document and ask questions using retrieval-augmented generation.",
    )

    st.markdown(
        """
        <div class="hero-card">
            <h2>Chat with your documents.</h2>
            <p>
                Upload a PDF and ask questions about its content.
                CareerPilot uses document retrieval to provide relevant answers.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded_document = st.file_uploader(
        "Upload your PDF document",
        type=["pdf"],
        key="document_upload",
    )

    if uploaded_document:

        if st.button("Process Document"):

            temp_path = None

            try:
                with st.spinner("Processing document..."):

                    temp_path = save_uploaded_pdf(uploaded_document)

                    ingest_pdf(
                        temp_path,
                        uploaded_document.name,
                    )

                    st.session_state.document_ready = True

                st.success(
                    "Document processed successfully!"
                )

            except Exception as error:
                st.session_state.document_ready = False
                st.error(
                    f"Document processing failed: {error}"
                )

            finally:
                if temp_path and os.path.exists(temp_path):
                    os.remove(temp_path)

    if st.session_state.document_ready:

        st.divider()
        st.subheader("Ask Your Document")

        document_question = st.text_input(
            "Enter your question",
            placeholder="What are the main points in this document?",
        )

        if st.button("Get Answer"):

            if not document_question.strip():
                st.warning("Please enter a question.")

            else:
                try:
                    with st.spinner("Searching your document..."):

                        answer = answer_from_documents(
                            document_question
                        )

                    st.subheader("Answer")
                    display_result(answer)

                except Exception as error:
                    st.error(
                        f"Unable to answer your question: {error}"
                    )


# =========================================================
# 4. JOB SEARCH
# =========================================================

elif page == "Job Search":

    show_page_header(
        "🔎 Job Search Assistant",
        "Find relevant job opportunities with help from an AI agent.",
    )

    st.markdown(
        """
        <div class="hero-card">
            <h2>Find opportunities that match your goals.</h2>
            <p>
                Describe your preferred role, skills, experience and location.
                The AI agent will help you explore relevant opportunities.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)

    with col1:

        job_role = st.text_input(
            "Preferred Job Role",
            placeholder="Example: Data Scientist",
        )

        job_location = st.text_input(
            "Preferred Location",
            placeholder="Example: Hyderabad",
        )

    with col2:

        job_skills = st.text_input(
            "Your Skills",
            placeholder="Example: Python, SQL, Machine Learning",
        )

        experience = st.selectbox(
            "Experience Level",
            [
                "Fresher",
                "Internship",
                "0-1 Years",
                "1-3 Years",
                "3+ Years",
            ],
        )

    if st.button("Find Job Opportunities"):

        if not job_role.strip():
            st.warning("Please enter your preferred job role.")

        else:

            job_query = f"""
            Help me search for job opportunities using the following details.

            Preferred role: {job_role}
            Location: {job_location}
            Skills: {job_skills}
            Experience level: {experience}

            Provide relevant job-search guidance.
            Include useful job platforms or search links when available.
            Do not invent live job openings or claim that a position is active
            unless that information has been verified.
            """

            try:
                with st.spinner("AI Agent is working..."):

                    result = run_agent(job_query)

                st.subheader("Job Search Results")
                display_result(result)

            except Exception as error:
                st.error(
                    f"Job search failed: {error}"
                )


# =========================================================
# 5. INTERVIEW PREPARATION
# =========================================================

elif page == "Interview Preparation":

    show_page_header(
        "🎯 Interview Preparation",
        "Prepare for technical and HR interviews with AI-generated questions.",
    )

    st.markdown(
        """
        <div class="hero-card">
            <h2>Prepare with confidence.</h2>
            <p>
                Generate role-specific interview questions and practice
                answering them with structured guidance.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)

    with col1:

        interview_role = st.text_input(
            "Target Job Role",
            placeholder="Example: Python Developer",
        )

    with col2:

        interview_type = st.selectbox(
            "Interview Type",
            [
                "Technical Interview",
                "HR Interview",
                "Behavioral Interview",
                "Mixed Interview",
            ],
        )

    interview_skills = st.text_area(
        "Topics or Skills to Practice",
        placeholder="Example: Python, SQL, OOP, Machine Learning",
        height=100,
    )

    if st.button("Generate Interview Questions"):

        if not interview_role.strip():
            st.warning("Please enter a job role.")

        else:

            interview_request = f"""
            Prepare me for an interview.

            Job role: {interview_role}
            Interview type: {interview_type}
            Topics and skills: {interview_skills}

            Generate relevant interview questions.
            Provide clear explanations and guidance for answering them.
            """

            try:
                with st.spinner(
                    "Preparing your interview questions..."
                ):

                    result = generate_response(
                        interview_request,
                        system_instruction=INTERVIEW_PROMPT,
                    )

                st.subheader(
                    "Your Interview Preparation Guide"
                )
                display_result(result)

            except Exception as error:
                st.error(
                    f"Could not generate questions: {error}"
                )


# =========================================================
# 6. AI MOCK INTERVIEW
# =========================================================

elif page == "AI Mock Interview":

    show_page_header(
        "🎤 AI Mock Interview",
        "Practice answering interview questions and receive AI feedback.",
    )

    st.markdown(
        """
        <div class="hero-card">
            <h2>Your personal interview practice room.</h2>
            <p>
                Choose your target role, answer interview questions
                and get feedback to improve your performance.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    mock_role = st.text_input(
        "Target Job Role",
        placeholder="Example: Data Analyst",
        key="mock_role",
    )

    mock_level = st.selectbox(
        "Interview Level",
        [
            "Fresher",
            "Entry Level",
            "Intermediate",
            "Experienced",
        ],
        key="mock_level",
    )

    if st.button("Start Mock Interview"):

        if not mock_role.strip():
            st.warning(
                "Please enter your target job role."
            )

        else:

            st.session_state.mock_messages = []

            first_question_prompt = f"""
            Start a mock interview for the role of {mock_role}.
            Candidate level: {mock_level}.

            Ask one interview question at a time.
            Start with a suitable first question.
            Do not provide the answer immediately.
            """

            try:
                with st.spinner(
                    "Preparing your first question..."
                ):

                    first_question = generate_response(
                        first_question_prompt,
                        system_instruction=MOCK_INTERVIEW_PROMPT,
                    )

                st.session_state.mock_messages.append(
                    {
                        "role": "assistant",
                        "content": str(first_question),
                    }
                )

            except Exception as error:
                st.error(
                    f"Could not start the interview: {error}"
                )

    # DISPLAY MOCK INTERVIEW CONVERSATION

    for message in st.session_state.mock_messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # CANDIDATE ANSWER

    if st.session_state.mock_messages:

        candidate_answer = st.chat_input(
            "Type your interview answer..."
        )

        if candidate_answer:

            st.session_state.mock_messages.append(
                {
                    "role": "user",
                    "content": candidate_answer,
                }
            )

            with st.chat_message("user"):
                st.markdown(candidate_answer)

            conversation = "\n".join(
                [
                    f'{msg["role"]}: {msg["content"]}'
                    for msg in st.session_state.mock_messages
                ]
            )

            with st.chat_message("assistant"):

                with st.spinner("Evaluating your answer..."):

                    try:
                        feedback_prompt = f"""
                        You are conducting a mock interview.

                        Target role: {mock_role}
                        Candidate level: {mock_level}

                        Interview conversation:
                        {conversation}

                        Evaluate the candidate's latest answer.

                        Provide:
                        1. What was good about the answer.
                        2. What could be improved.
                        3. A suggested stronger answer.
                        4. The next interview question.

                        Ask only one next question at a time.
                        """

                        feedback = generate_response(
                            feedback_prompt,
                            system_instruction=MOCK_INTERVIEW_PROMPT,
                        )

                        st.markdown(str(feedback))

                        st.session_state.mock_messages.append(
                            {
                                "role": "assistant",
                                "content": str(feedback),
                            }
                        )

                    except Exception as error:
                        st.error(
                            f"Unable to evaluate your answer: {error}"
                        )

    if st.session_state.mock_messages:

        if st.button("End and Reset Interview"):
            st.session_state.mock_messages = []
            st.rerun()


# =========================================================
# APPLICATION FOOTER
# =========================================================

st.divider()

st.markdown(
    """
    <div style="
        text-align:center;
        padding:15px 0;
        color:#777187;
        font-size:12px;">

        CareerPilot AI · Your Personal AI Career Assistant

    </div>
    """,
    unsafe_allow_html=True,
)
