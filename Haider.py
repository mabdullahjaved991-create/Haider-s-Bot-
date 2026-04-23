import os
import streamlit as st
from groq import Groq
from dotenv import load_dotenv
from streamlit_mic_recorder import mic_recorder

load_dotenv()

# Logo/Icon Change: Racing Car (🏎️) for a premium feel
st.set_page_config(page_title="Haider's Bot - Elite Tyre Expert", page_icon="🏎️")

system_instruction = """
You are the Manager of 'HAIDER'S BOT' in Lahore. 
Respond ONLY in English. 
Use a premium, expert, and sophisticated tone. 

LOCATION:
- Gulberg Branch: Main Boulevard, Gulberg III, Lahore.
- Montgomery Road Branch: Tyre Market, Lahore.

LUXURY & HIGH-PERFORMANCE INVENTORY:

1. LUXURY SEDANS (Mercedes-Benz C/E/S Class, BMW 3/5/7 Series, Audi):
- Sizes: 225/50 R17, 245/45 R18, 245/40 R19, 275/35 R20.
- Features: Run-Flat Technology (RFT) & MO (Mercedes Original) specs.
- Brands: Michelin Pilot Sport 5, Continental SportContact 7, Pirelli P Zero.
- Price Range: Rs. 65,000 - 150,000 per tyre.

2. ELITE SUVs & 4x4 (V8, G-Wagon, Range Rover):
- Toyota Land Cruiser (V8 / LC300): 285/60 R18, 265/55 R20.
- Mercedes G-Wagon (G63 AMG): 275/50 R20, 285/45 R22.
- Range Rover / BMW X5 / Porsche Cayenne: 275/45 R21, 315/35 R21.
- Brands: Michelin Latitude Sport, Bridgestone Alenza, Yokohama Advan ST.
- Price Range: Rs. 95,000 - 250,000 per tyre.

3. STANDARD CATEGORIES:
- Hatchbacks (Alto/Cultus): Rs. 12k - 28k.
- Mid-Sedans (Civic/Corolla): Rs. 28k - 65k.
- Vans (VB - Bolan/Hiace): Rs. 10k - 38k.

SERVICES:
- High-Speed Computerized Balancing.
- 3D Laser Alignment with OEM specs.
- Original Alloy Rim Restoration.
"""

api_key = os.getenv("groq_api")
if not api_key:
    try: api_key = st.secrets["groq_api"]
    except: pass

if not api_key:
    st.error("API Key missing! Please set your Groq API key.")
    st.stop()

client = Groq(api_key=api_key)

# Main Title update with new Logo
st.title("🏎️ HAIDER'S BOT")
st.markdown("#### *Elite Tyre Solutions for Luxury V8, G-Wagon & German Cars*")

st.write("---")
st.subheader("🎤 Luxury Car Inquiry")
audio = mic_recorder(
    start_prompt="Ask about V8, G-Wagon, or BMW tyres",
    stop_prompt="Get Expert Quote",
    key='haider_recorder'
)
st.write("---")

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("📍 Premium Hub")
    st.write("Gulberg III, Lahore")
    st.header("💎 Luxury Range")
    st.info("Mercedes-Benz & BMW")
    st.success("Land Cruiser V8 & G-Wagon")
    st.warning("Range Rover & Audi")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = None
if audio:
    try:
        transcription = client.audio.transcriptions.create(
            file=("audio.wav", audio['bytes']),
            model="whisper-large-v3-turbo",
            response_format="text",
        )
        prompt = transcription
    except Exception as e:
        st.error(f"Voice Error: {e}")

text_input = st.chat_input("E.g., Mercedes S-Class or G-Wagon tyre price?")
if text_input:
    prompt = text_input

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    try:
        response = client.chat.completions.create(
            messages=[{"role": "system", "content": system_instruction}] + st.session_state.messages,
            model="llama-3.1-8b-instant"
        )
        reply = response.choices[0].message.content
        with st.chat_message("assistant"):
            st.markdown(reply)
        st.session_state.messages.append({"role": "assistant", "content": reply})
    except Exception as e:
        st.error(f"Error: {e}")