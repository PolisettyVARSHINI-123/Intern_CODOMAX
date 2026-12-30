import os
import time
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai import errors
# -----------------------------------------
#  Load Environment Variables
# -----------------------------------------

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    st.error("Gemini API key not found. Check your .env file.")
    st.stop()
# -----------------------------------------
#  Configure Streamlit Page
# -----------------------------------------

st.set_page_config(
    page_title="Gemini AI Chatbot",
    page_icon="🤖",
    layout="centered"
)
# -----------------------------------------
#  Create Gemini Client
# -----------------------------------------

@st.cache_resource
def get_client():
    return genai.Client(
        api_key=API_KEY
    )
client = get_client()
# -----------------------------------------
#  Application Title
# -----------------------------------------

st.title("🤖 Gemini AI Chatbot")
st.caption("Your personal AI assistant powered by Google Gemini")
# -----------------------------------------
#  Sidebar - Custom Instructions
# -----------------------------------------

st.sidebar.title("⚙️ Settings")
system_instruction = st.sidebar.text_area(
    "Custom AI Instructions",
    value="You are a friendly AI assistant. Give clear and simple answers.",
    height=120
)
st.sidebar.caption("Change the AI behaviour using your own instructions.")

# -----------------------------------------
#  Initialize Session State
# -----------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []
if "chat" not in st.session_state:
    st.session_state.chat = None
if "active_instruction" not in st.session_state:
    st.session_state.active_instruction = None
# -----------------------------------------
#  Create New Gemini Chat Session
# -----------------------------------------

def create_new_chat(instruction):
    st.session_state.chat = client.chats.create(
        model="gemini-3.5-flash-lite",
        config=types.GenerateContentConfig(
            system_instruction=instruction,
            max_output_tokens=500,
            temperature=0.7
        )
    )
    st.session_state.active_instruction = instruction

# Start a chat if needed
if (
    st.session_state.chat is None
    or st.session_state.active_instruction != system_instruction
):
    create_new_chat(system_instruction)
    st.session_state.messages = []
# -----------------------------------------
#  New Chat Button
# -----------------------------------------

if st.sidebar.button("🆕 New Chat", use_container_width=True):
    st.session_state.messages = []
    create_new_chat(system_instruction)
    st.rerun()
# -----------------------------------------
#  Clear Chat Button
# -----------------------------------------

if st.sidebar.button("🗑️ Clear Chat", use_container_width=True):
    st.session_state.messages = []
    create_new_chat(system_instruction)
    st.rerun()
# -----------------------------------------
#  Display Chat History
# -----------------------------------------


for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

prompt = st.chat_input("Ask Gemini anything...")
if prompt:
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })
    try:
        with st.chat_message("assistant"):
            with st.spinner("Gemini is thinking..."):
                response = None

                # Retry logic for temporary server errors
                for attempt in range(3):
                    try:
                        response = st.session_state.chat.send_message(
                            message=prompt
                        )
                        break
                    except errors.APIError as e:
                        if e.code == 503 and attempt < 2:
                            st.warning(
                                f"Gemini is busy. Retrying ({attempt + 1}/3)..."
                            )
                            time.sleep(5 * (2 ** attempt))
                        else:
                            raise
                if response is None:
                    raise RuntimeError(
                        "Gemini could not generate a response."
                    )
                answer = response.text or "No text response received."
            st.markdown(answer)

            # Token usage
            usage = response.usage_metadata
            if usage:
                st.caption(
                    f"Input tokens: {usage.prompt_token_count or 0} | "
                    f"Output tokens: {usage.candidates_token_count or 0} | "
                    f"Total tokens: {usage.total_token_count or 0}"
                )
        # Save assistant response
        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

    except errors.APIError as e:
        st.error(f"Gemini API Error: {e.code} - {e.message}")
        st.info(
            "Please wait a little and try again. "
            "Check your API quota if the problem continues."
        )
        # Remove failed user message from displayed history
        st.session_state.messages.pop()
    except Exception as e:
        st.error(f"Unexpected Error: {e}")
        st.session_state.messages.pop()
# -----------------------------------------
#  Sidebar Information
# -----------------------------------------

st.sidebar.divider()
st.sidebar.subheader("About")
st.sidebar.write(
    "This application uses Google's Gemini API "
    "to generate AI responses."
)
st.sidebar.write("Features:")
st.sidebar.write(
    "- AI Chat\n"
    "- Conversation History\n"
    "- Custom Instructions\n"
    "- Token Usage Tracking\n"
    "- Error Handling"
)
st.sidebar.caption("Built with Python and Streamlit")
