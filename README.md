# AI Music Generator

A browser-based, algorithmic music composition demo built with Python and Streamlit. Choose a mood, tempo, duration and seed to generate an original instrumental WAV track.

## Features
- Mood presets: Calm, Happy, Sad and Energetic
- Tempo and duration controls
- Reproducible compositions using a random seed
- Melody, chord and bass layers
- WAV preview and download

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## How it works
The current version uses rule-based procedural composition: musical scales, chord progressions, rhythmic patterns and seeded variation. It generates audio locally and does not require an API key.

**Transparency note:** This is an AI-inspired algorithmic music generator, not a trained deep-learning music model. The project is a foundation that can later be extended with a generative model.

## Tech stack
Python · Streamlit · NumPy
