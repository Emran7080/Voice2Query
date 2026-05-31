import streamlit as st
import sqlite3
import os
from google import genai
from google.genai import types

# --- CONFIGURATION & CLIENT INITIALIZATION ---
# Replace with your actual Gemini API Key!
GEMINI_KEY = "AIzaSyDOBGHUGY3R6tRzEuyfTLFVnYp2n2mYHDQ" 
client = genai.Client(api_key=GEMINI_KEY)
DB_PATH = "database.db"

# --- PIPELINE FUNCTIONS ---
def transcribe_speech_with_gemini(uploaded_file):
    """Saves the uploaded file temporarily and sends it to Gemini for Speech-to-Text."""
    # Create a temp directory if it doesn't exist
    os.makedirs("temp", exist_ok=True)
    temp_path = os.path.join("temp", uploaded_file.name)
    
    # Write the uploaded file stream into a local file
    with open(temp_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
        
    try:
        # Upload to Google's file manager API
        audio_file_upload = client.files.upload(file=temp_path)
        
        prompt = "Process the audio file and generate a precise transcription text. Return ONLY the spoken words."
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[prompt, audio_file_upload]
        )
        
        # Clean up temp file
        os.remove(temp_path)
        return response.text.strip()
    except Exception as e:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        st.error(f"Gemini Speech-to-Text Error: {e}")
        return None

def translate_text_to_sql(text_question):
    """Converts the transcribed text into a SQLite query using Gemini."""
    system_instruction = """
    You are an expert SQLite translator. 
    Your database has four tables matching this exact schema:
    1. students (student_id, first_name, city, department)
    2. courses (course_id, course_name, credits)
    3. exams (exam_id, student_id, course_id, grade)
    4. professors (professor_id, professor_name, department)

    Translate the user's natural language question into a working SQLite query.
    Return ONLY the executable SQL code string. Do NOT wrap it in markdown code blocks like ```sql. Do not include any words other than the raw SQL code.
    """
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=text_question,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.0
            )
        )
        return response.text.strip()
    except Exception as e:
        st.error(f"Gemini Text-to-SQL Error: {e}")
        return None

def execute_sql(sql_query):
    """Runs the generated SQL query against your local database file."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(sql_query)
        
        # Fetch columns to display nice headers in Streamlit
        columns = [description[0] for description in cursor.description]
        results = cursor.fetchall()
        
        conn.close()
        return columns, results
    except sqlite3.Error as e:
        st.error(f"SQLite Execution Error: {e}")
        return None, None

# --- STREAMLIT DASHBOARD UI ---
st.set_page_config(page_title="Voice2Query System", page_icon="🎙️", layout="centered")

st.title("🎙️ Voice2Query Dashboard")
st.subheader("Speech-to-SQL Relational Database Engine")
st.write("Upload a voice recording containing a question about your University Database, and watch the AI transcribe, translate, and query your records in real-time.")

st.divider()

# Sidebar showing the database blueprint (excellent for your final exam demonstration!)
with st.sidebar:
    st.header("📋 Database Schema Info")
    st.markdown("""
    **Tables available:**
    * 🧑‍🎓 `students` (*student_id, first_name, city, department*)
    * 📚 `courses` (*course_id, course_name, credits*)
    * 📝 `exams` (*exam_id, student_id, course_id, grade*)
    * 👨‍🏫 `professors` (*professor_id, professor_name, department*)
    """)
    st.info(f"Connected database file: `{DB_PATH}`")

# 1. AUDIO FILE UPLOADER WIDGET
audio_file = st.file_uploader("Upload your audio file (.mp3, .wav)", type=["mp3", "wav"])

if audio_file is not None:
    # Render an interactive audio playback slider right in the browser
    st.audio(audio_file, format='audio/mp3')
    
    # Processing button
    if st.button("🚀 Process Voice Query", type="primary"):
        
        # --- PHASE 1: Speech-to-Text ---
        with st.spinner("🎙️ Transcribing audio with Gemini..."):
            transcript = transcribe_speech_with_gemini(audio_file)
            
        if transcript:
            st.success("✨ Audio Successfully Transcribed!")
            st.info(f"**Transcribed text:** \"{transcript}\"")
            
            # --- PHASE 2: Text-to-SQL ---
            with st.spinner("🤖 Translating text to SQL syntax..."):
                sql_query = translate_text_to_sql(transcript)
                
            if sql_query:
                st.code(sql_query, language="sql")
                
                # --- PHASE 3: Database Execution ---
                with st.spinner("📊 Refreshing database records..."):
                    columns, rows = execute_sql(sql_query)
                    
                if rows is not None:
                    st.subheader("🎉 Results from Database:")
                    if len(rows) == 0:
                        st.warning("No records matched your query parameters.")
                    else:
                        # Render results inside a beautiful, searchable spreadsheet grid!
                        import pandas as pd
                        df = pd.DataFrame(rows, columns=columns)
                        st.dataframe(df, use_container_width=True)