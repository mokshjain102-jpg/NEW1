import streamlit as st
from music_engine import generate_track

st.set_page_config(page_title="AI Music Generator", page_icon="🎵", layout="centered")
st.title("🎵 AI Music Generator")
st.caption("Create a short original instrumental track with procedural composition.")

with st.sidebar:
    st.header("Composition settings")
    mood = st.selectbox("Mood", ["Calm", "Happy", "Sad", "Energetic"])
    bpm = st.slider("Tempo (BPM)", min_value=50, max_value=180, value=100)
    duration = st.slider("Duration (seconds)", min_value=5, max_value=60, value=20)
    seed = st.number_input("Variation seed", min_value=0, max_value=999999, value=7, step=1)
    st.caption("Change the seed to generate a different arrangement.")

st.write("Pick your settings and generate a fresh melody with chords and bass.")
if st.button("✨ Generate music", type="primary", use_container_width=True):
    with st.spinner("Composing your track..."):
        audio_bytes = generate_track(mood, bpm, duration, int(seed))
    st.session_state["generated_audio"] = audio_bytes
    st.session_state["track_details"] = (mood, bpm, duration, seed)

if "generated_audio" in st.session_state:
    details = st.session_state["track_details"]
    st.success(f"Track generated · {details[0]} mood · {details[1]} BPM · {details[2]} seconds")
    st.audio(st.session_state["generated_audio"], format="audio/wav")
    st.download_button("⬇️ Download WAV", data=st.session_state["generated_audio"],
                       file_name="generated_instrumental.wav", mime="audio/wav",
                       use_container_width=True)

st.divider()
st.subheader("How it works")
st.write("This starter project uses musical scales, chord progressions, layered waveforms and seeded variation to compose audio locally. It is an algorithmic, AI-inspired demo rather than a trained deep-learning model.")
