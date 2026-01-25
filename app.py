"""
Streamlit application for Quiz Generator with Google Gemini support.
"""

import streamlit as st
from chatbot import Chatbot
from config import Config


def initialize_session_state():
    """Initialize Streamlit session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "api_key" not in st.session_state:
        st.session_state.api_key = None
    if "chatbot" not in st.session_state:
        st.session_state.chatbot = None
    if "enable_web_search" not in st.session_state:
        st.session_state.enable_web_search = False


def create_chatbot(api_key: str = None):
    """Create and initialize chatbot instance."""
    try:
        chatbot = Chatbot(api_key=api_key)
        return chatbot, None
    except ValueError as e:
        return None, str(e)
    except Exception as e:
        return None, str(e)


def main():
    """Main Streamlit application."""
    st.set_page_config(
        page_title="Quiz Generator - Gemini",
        page_icon="📝",
        layout="centered"
    )
    
    st.title("📝 Quiz Generator")
    st.caption("Powered by Google Gemini - Generate practice questions for your exams")
    
    # Initialize session state
    initialize_session_state()
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # API Key Input
        st.subheader("Gemini API Key")
        api_key_input = st.text_input(
            "Enter Gemini API Key",
            type="password",
            value=st.session_state.api_key or "",
            help="Enter your Gemini API key here or set GEMINI_API_KEY in .env file"
        )
        
        # Update API key if changed
        if api_key_input != st.session_state.api_key:
            st.session_state.api_key = api_key_input if api_key_input else None
            st.session_state.chatbot = None
        
        # Initialize chatbot if API key is available
        if st.session_state.api_key:
            if st.session_state.chatbot is None:
                chatbot, error = create_chatbot(st.session_state.api_key)
                if error:
                    st.error(f"Error: {error}")
                    st.session_state.chatbot = None
                else:
                    st.session_state.chatbot = chatbot
                    st.success("✅ Connected to Gemini")
        else:
            # Try to use config API key
            config_key = Config.get_api_key()
            if config_key:
                if st.session_state.chatbot is None:
                    chatbot, error = create_chatbot(config_key)
                    if error:
                        st.warning(f"Config API key error: {error}")
                        st.session_state.chatbot = None
                    else:
                        st.session_state.chatbot = chatbot
                        st.info("✅ Using API key from .env file")
            else:
                st.warning("⚠️ Please enter your Gemini API key to start chatting")
                st.info("💡 Get your free API key from [Google AI Studio](https://makersuite.google.com/app/apikey)")
                st.session_state.chatbot = None
        
        # Web Search Toggle
        st.divider()
        st.subheader("🔍 Web Search")
        enable_web_search = st.checkbox(
            "Enable Real-Time Web Search",
            value=st.session_state.enable_web_search,
            help="Enable Google Search grounding for real-time information. "
                 "This allows the chatbot to access current data from the web."
        )
        if enable_web_search != st.session_state.enable_web_search:
            st.session_state.enable_web_search = enable_web_search
        
        if enable_web_search:
            st.info("🌐 Web search is enabled. The chatbot can access real-time information from the internet.")
        
        # Clear chat button
        st.divider()
        if st.button("🗑️ Clear Chat"):
            st.session_state.messages = []
            st.rerun()
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if st.session_state.chatbot:
        if prompt := st.chat_input("Ask me to generate quiz questions for your test..."):
            # Add user message to chat history
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # Get AI response
            with st.chat_message("assistant"):
                spinner_text = "🔍 Searching the web..." if st.session_state.enable_web_search else "Generating questions..."
                with st.spinner(spinner_text):
                    try:
                        response = st.session_state.chatbot.chat(
                            prompt, 
                            enable_web_search=st.session_state.enable_web_search
                        )
                        st.markdown(response)
                        st.session_state.messages.append({"role": "assistant", "content": response})
                    except Exception as e:
                        error_message = str(e)
                        # Display formatted error messages
                        if "⚠️" in error_message or "❌" in error_message:
                            st.markdown(error_message)
                        else:
                            st.error(f"Error: {error_message}")
                        st.session_state.messages.append({"role": "assistant", "content": error_message})
    else:
        st.info("👆 Please configure your API key in the sidebar to start generating quiz questions")


if __name__ == "__main__":
    main()
