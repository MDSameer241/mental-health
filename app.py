import os
import streamlit as st
import google.generativeai as genai
from PIL import Image
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GOOGLE_API_KEY")
if not API_KEY:
    st.error("API key not found. Please ensure your .env file contains GOOGLE_API_KEY")
    
genai.configure(api_key=API_KEY)

def get_gemini_response(question):
    model = genai.GenerativeModel('models/gemini-2.5-flash')
    response = model.generate_content(question)
    return response.text

def get_gemini_vision_response(prompt, image):
    model = genai.GenerativeModel('models/gemini-2.5-flash')
    if prompt:
        response = model.generate_content([prompt, image])
    else:
        response = model.generate_content(image)
    return response.text

def chat_with_gemini(question, chat_session):
    try:
        response = chat_session.send_message(question, stream=True)
        return response
    except Exception as e:
        st.error(f"Error: {e}")
        return None

def main():
    st.set_page_config(page_title="Mental Health Chatbot", layout="wide")
    
    if 'chat_session' not in st.session_state:
        model = genai.GenerativeModel('models/gemini-2.5-flash')
        st.session_state.chat_session = model.start_chat(history=[])
    
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
        
    st.sidebar.title("Features")
    app_mode = st.sidebar.selectbox(
        "Choose the mode",
        ["Simple Q&A", "Chat & Image Analysis"]
    )
    
    if app_mode == "Simple Q&A":
        st.header("Mental Health Q&A")
        question = st.text_input("Ask a question:", key="qa_input")
        
        if st.button("Get Answer", key="qa_button"):
            if question:
                with st.spinner("Generating response..."):
                    response = get_gemini_response(question)
                    st.markdown("### Response:")
                    st.write(response)
            else:
                st.warning("Please enter a question.")
    
    elif app_mode == "Chat & Image Analysis":
        st.header("Chat with Mental Health Assistant")
        
        for i, (role, text) in enumerate(st.session_state.chat_history):
            if role == "You":
                st.markdown(f"<div style='background-color:#e6f7ff;padding:10px;border-radius:5px;margin-bottom:10px'><b>You:</b> {text}</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div style='background-color:#f0f0f0;padding:10px;border-radius:5px;margin-bottom:10px'><b>Assistant:</b> {text}</div>", unsafe_allow_html=True)
        
        col1, col2 = st.columns([3, 1])
        with col1:
            question = st.text_input("Your message:", key="chat_input")
        
        with col2:
            send_pressed = st.button("Send", key="chat_button")
            clear_pressed = st.button("Clear History")
            
        if send_pressed:
            if question:
                st.session_state.chat_history.append(("You", question))
                
                with st.spinner("Thinking..."):
                    response = chat_with_gemini(question, st.session_state.chat_session)
                    
                    if response:
                        placeholder = st.empty()
                        full_response = ""
                        
                        for chunk in response:
                            full_response += chunk.text
                            placeholder.markdown(f"<div style='background-color:#f0f0f0;padding:10px;border-radius:5px;margin-bottom:10px'><b>Assistant:</b> {full_response}</div>", unsafe_allow_html=True)
                        
                        st.session_state.chat_history.append(("Assistant", full_response))
                        st.experimental_rerun()
            else:
                st.warning("Please enter a message.")
        
        if clear_pressed:
            st.session_state.chat_history = []
            model = genai.GenerativeModel('models/gemini-2.5-flash')
            st.session_state.chat_session = model.start_chat(history=[])
            st.experimental_rerun()
            
        st.markdown("---")
        st.subheader("Image Analysis")
        
        uploaded_file = st.file_uploader("Upload an image for analysis:", type=["jpg", "jpeg", "png"])
        
        if uploaded_file:
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Image", use_column_width=True)
            
            prompt = st.text_input("Describe what you want to know about the image (optional):", key="vision_input")
            
            if st.button("Analyze Image"):
                with st.spinner("Analyzing image..."):
                    try:
                        response = get_gemini_vision_response(prompt, image)
                        st.markdown("### Analysis:")
                        st.write(response)
                        
                        if prompt:
                            st.session_state.chat_history.append(("You", f"[Image Analysis] {prompt}"))
                        else:
                            st.session_state.chat_history.append(("You", "[Image uploaded for analysis]"))
                            
                        st.session_state.chat_history.append(("Assistant", response))
                    except Exception as e:
                        st.error(f"Error analyzing image: {e}")

if __name__ == "__main__":
    main()
