
import os
from datetime import datetime

import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from google import genai
from google.genai import types

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="SocialBridge",
    page_icon="💬",
    layout="wide"
)

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

# ---------------- AI CLIENT ----------------

@st.cache_resource
def get_ai_client():
    if not API_KEY:
        return None
    return genai.Client(api_key=API_KEY)


client = get_ai_client()

# ---------------- SESSION STATE ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "history" not in st.session_state:
    st.session_state.history = []

if "scenario" not in st.session_state:
    st.session_state.scenario = "Introducing Yourself"

if "session_saved" not in st.session_state:
    st.session_state.session_saved = False

# ---------------- CONVERSATION SCENARIOS ----------------

scenarios = {
    "Introducing Yourself":
        "You are meeting someone new. Start with a friendly introduction.",

    "Classroom Interaction":
        "You are a friendly college student having a conversation with a classmate.",

    "Job Interview":
        "You are a professional interviewer conducting a beginner-level job interview.",

    "Group Conversation":
        "You are participating in a friendly group discussion about everyday interests."
}

# ---------------- AI CONVERSATION FUNCTION ----------------

def generate_ai_response(user_message, scenario):

    if client is None:
        return "API key not found. Please check your .env file."

    conversation_history = []

    for message in st.session_state.messages:
        role = "model" if message["role"] == "assistant" else "user"

        conversation_history.append({
            "role": role,
            "parts": [{"text": message["content"]}]
        })

    system_instruction = f"""
    You are SocialBridge, an AI-powered social communication
    practice partner.

    Current scenario: {scenario}

    Your role:
    1. Act like a realistic person in the selected situation.
    2. Respond naturally to the user's latest message.
    3. Remember the earlier conversation.
    4. Keep replies friendly, short and easy to understand.
    5. Ask one relevant follow-up question when appropriate.
    6. Never mock or judge the user's communication.
    7. Encourage the user without exaggerating praise.
    8. Stay within the selected scenario.
    9. Do not give a score during the conversation.

    You are helping the user practise communication,
    not diagnosing or treating social anxiety.
    """

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=conversation_history,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.7,
                max_output_tokens=180
            )
        )

        if response.text:
            return response.text.strip()

        return "I didn't quite understand that. Could you try again?"

    except Exception as error:
        return (
            "I couldn't connect to the AI service. "
            "Please check your internet connection and API setup. "
            f"Technical detail: {str(error)[:250]}"
        )


# ---------------- RESPONSE FEEDBACK ----------------

def analyse_response(text):

    words = text.split()
    word_count = len(words)

    feedback = []

    if word_count < 5:
        feedback.append(
            "Try adding more detail to make your response clearer."
        )
    else:
        feedback.append(
            "You provided a reasonably detailed response."
        )

    if any(word in text.lower() for word in
           ["because", "for example", "also", "therefore"]):
        feedback.append(
            "You included supporting information or an explanation."
        )
    else:
        feedback.append(
            "Consider adding a reason or example to support your answer."
        )

    if text.strip().endswith((".", "!", "?")):
        feedback.append(
            "Your response uses sentence-ending punctuation."
        )
    else:
        feedback.append(
            "Consider using punctuation to improve readability."
        )

    return feedback, word_count


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.title("💬 SocialBridge")

    st.caption("Social Communication Practice Platform")

    page = st.radio(
        "Navigation",
        ["Home", "Practice Session", "My Progress", "About"]
    )

    st.divider()

    st.caption("Practice at your own pace.")

# ---------------- HOME PAGE ----------------

if page == "Home":

    st.title("Welcome to SocialBridge")

    st.subheader("Practice conversations. Build confidence.")

    st.write(
        "An interactive platform designed to help users "
        "practise everyday social and professional conversations."
    )

    col1, col2 = st.columns(2)

    with col1:
        st.info(
            "🎯 Practise different real-life conversation scenarios."
        )

    with col2:
        st.success(
            "📊 Receive structured feedback on your responses."
        )

    st.divider()

    st.markdown("### How does it work?")

    st.write("1. Select a conversation scenario.")
    st.write("2. Respond naturally to the AI conversation partner.")
    st.write("3. Review your communication feedback.")
    st.write("4. Track your practice sessions.")

    st.divider()

    if st.button("Start Practising", type="primary"):

        st.session_state.messages = []
        st.session_state.session_saved = False

        st.rerun()

# ---------------- PRACTICE SESSION ----------------

elif page == "Practice Session":

    st.title("Conversation Practice")

    st.write(
        "Choose a situation and practise a conversation "
        "with your AI communication partner."
    )

    selected_scenario = st.selectbox(
        "Select a scenario",
        list(scenarios.keys()),
        index=list(scenarios.keys()).index(
            st.session_state.scenario
        )
    )

    if selected_scenario != st.session_state.scenario:
        st.session_state.scenario = selected_scenario
        st.session_state.messages = []
        st.session_state.session_saved = False

    if st.button("Start New Session"):

        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "Hello! It's nice to meet you. "
                    "Would you like to introduce yourself?"
                )
            }
        ]

        st.session_state.session_saved = False

        st.rerun()

    st.divider()

    # Display conversation

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.write(message["content"])

    # User input

    user_input = st.chat_input(
        "Type your response here..."
    )

    if user_input:

        if not st.session_state.messages:
            st.warning("Please click Start New Session first.")

        else:

            st.session_state.messages.append({
                "role": "user",
                "content": user_input
            })

            with st.spinner("SocialBridge is thinking..."):

                reply = generate_ai_response(
                    user_input,
                    scenarios[selected_scenario]
                )

            st.session_state.messages.append({
                "role": "assistant",
                "content": reply
            })

            st.session_state.session_saved = False

            st.rerun()

    # Feedback section

    user_messages = [
        message["content"]
        for message in st.session_state.messages
        if message["role"] == "user"
    ]

    if user_messages:

        st.divider()

        st.markdown("### Review Your Practice")

        if st.button("Generate Feedback"):

            combined_text = " ".join(user_messages)

            feedback, count = analyse_response(combined_text)

            col1, col2 = st.columns(2)

            with col1:
                st.metric("Total Words", count)

            with col2:
                st.metric(
                    "Responses",
                    len(user_messages)
                )

            st.markdown("#### Communication Feedback")

            for item in feedback:
                st.write("•", item)

            st.caption(
                "This feedback is based on basic text patterns. "
                "It is not a psychological assessment."
            )

            if not st.session_state.session_saved:

                st.session_state.history.append({
                    "scenario": selected_scenario,
                    "date": datetime.now().strftime(
                        "%d-%m-%Y %H:%M"
                    ),
                    "words": count,
                    "responses": len(user_messages)
                })

                st.session_state.session_saved = True

# ---------------- PROGRESS PAGE ----------------

elif page == "My Progress":

    st.title("My Practice History")

    if st.session_state.history:

        df = pd.DataFrame(st.session_state.history)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.metric(
            "Completed Sessions",
            len(df)
        )

    else:

        st.info(
            "No completed practice sessions yet. "
            "Complete a session to view your history."
        )

# ---------------- ABOUT PAGE ----------------

elif page == "About":

    st.title("About SocialBridge")

    st.write(
        "SocialBridge is an AI-based social communication "
        "practice platform. It provides interactive scenarios "
        "to help users practise everyday conversations."
    )

    st.markdown("### Main Features")

    st.write("- AI-powered conversation partner")
    st.write("- Scenario-based interaction")
    st.write("- Context-aware AI responses")
    st.write("- Basic communication feedback")
    st.write("- Practice session history")

    st.markdown("### Technologies Used")

    st.write("- Python")
    st.write("- Streamlit")
    st.write("- Google Gemini API")
    st.write("- Pandas")

    st.caption("Major Project I | Data Science")
