import streamlit as st
import requests

# Configuration
API_URL = "http://127.0.0.1:8000/chat"

ASSIGNMENTS = {
    "Unit 16 - Computing Research Project (Cyber Security)": "Unit-16",
    "Unit 35 - System Analysis and Design": "Unit-35",
    "Unit 17 - Business Process Support": "Unit-17",
    "Unit 36 - User Experience and Interface Design": "Unit-36"
}

# Page configuration
st.set_page_config(
    page_title="Assignment Assistant",
    page_icon="🎓",
    layout="wide"
)

# Header
st.title("🎓 Pearson BTEC HND Assignment Assistant")
st.caption("Your local AI-powered academic learning assistant")

# Initialise conversation history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar
with st.sidebar:

    st.header("📚 Assignment Workspace")

    selected_assignment = st.selectbox(
        "Select your assignment",
        list(ASSIGNMENTS.keys())
    )

    selected_unit = ASSIGNMENTS[selected_assignment]

    st.divider()

    st.subheader("🤖 AI Configuration")
    st.write("Model: Qwen3 4B")
    st.write("Backend: FastAPI")
    st.write("Mode: Local AI")
    st.write(f"Selected Unit: {selected_unit}")

    st.divider()

    if st.button("🗑️ Clear Conversation"):
        st.session_state.messages = []
        st.rerun()

    st.caption("Assignment Assistant v0.2")

# Current workspace
st.subheader(f"📖 {selected_assignment}")

st.info(
    "Ask questions, understand concepts, "
    "or get help with your assignment."
)

# Display conversation history
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        # Display sources for previous assistant messages
        if message["role"] == "assistant" and message.get("sources"):

            with st.expander("📚 View Knowledge Base Sources"):

                for index, source in enumerate(
                    message["sources"],
                    start=1
                ):

                    st.markdown(
                        f"**{index}. {source['document']}**"
                    )

                    st.caption(
                        f"Type: {source['source_type']} | "
                        f"Unit: {source['unit'] or 'Shared material'}"
                    )

                    st.caption(
                        f"Location: {source['location']}"
                    )

                    st.divider()

# Chat input
user_prompt = st.chat_input(
    "Ask your academic assistant..."
)

if user_prompt:

    # Display user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_prompt
    })

    with st.chat_message("user"):
        st.markdown(user_prompt)

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner("Researching your knowledge base and thinking..."):

            try:

                response = requests.post(
                    API_URL,
                    json={
                        "message": user_prompt,
                        "unit": selected_unit
                    },
                    timeout=300
                )

                response.raise_for_status()

                result = response.json()

                ai_answer = result["response"]
                sources = result.get("sources", [])

                st.markdown(ai_answer)

                # Display retrieved sources
                if sources:

                    with st.expander(
                        f"📚 Knowledge Base Sources ({len(sources)})"
                    ):

                        for index, source in enumerate(
                            sources,
                            start=1
                        ):

                            st.markdown(
                                f"**{index}. {source['document']}**"
                            )

                            st.caption(
                                f"Type: {source['source_type']} | "
                                f"Unit: {source['unit'] or 'Shared material'}"
                            )

                            st.caption(
                                f"Location: {source['location']}"
                            )

                            st.divider()

                else:

                    st.warning(
                        "No knowledge base sources were retrieved."
                    )

                # Save conversation
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": ai_answer,
                    "sources": sources
                })

            except requests.exceptions.ConnectionError:

                st.error(
                    "Cannot connect to the backend. "
                    "Please make sure FastAPI is running."
                )

            except requests.exceptions.Timeout:

                st.error(
                    "The AI request timed out. Please try again."
                )

            except requests.exceptions.RequestException as error:

                st.error(f"Backend error: {error}")

            except (KeyError, ValueError):

                st.error(
                    "Received an invalid response from the backend."
                )
