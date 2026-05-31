import os
import sqlite3
from google import genai
from google.genai import types

# 1. Initialize your Gemini Client using your free key
GEMINI_KEY = "AIzaSyDOBGHUGY3R6tRzEuyfTLFVnYp2n2mYHDQ"  # <-- Paste your Google AI Studio key here!
client = genai.Client(api_key=GEMINI_KEY)

def transcribe_speech_with_gemini(audio_path):
    """
    Task 1: Uses Gemini's native multimodal audio understanding to transcribe 
    the voice recording into text—completely bypassing OpenAI.
    """
    if not os.path.exists(audio_path):
        print(f"❌ Error: Audio file '{audio_path}' not found.")
        return None
        
    print(f"🎙️ [Step 1] Sending '{audio_path}' to Gemini for Speech-to-Text...")
    try:
        # First, upload the audio file to Google's file manager via the SDK
        audio_file_upload = client.files.upload(file=audio_path)
        
        # Ask Gemini to transcribe the audio clip
        prompt = "Process the audio file and generate a precise transcription text. Return ONLY the spoken words."
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[prompt, audio_file_upload]
        )
        return response.text.strip()
    except Exception as e:
        print(f"❌ Gemini Speech-to-Text Error: {e}")
        return None

def translate_text_to_sql(text_question):
    """Task 2: Converts the transcribed text into a SQLite query using Gemini."""
    print(f"🤖 [Step 2] Translating text to SQL using Gemini...")
    
    # Instructs Gemini exactly how your manual database tables look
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
                temperature=0.0  # Kept strict for high coding precision
            )
        )
        return response.text.strip()
    except Exception as e:
        print(f"❌ Gemini Text-to-SQL Error: {e}")
        return None

def execute_sql(sql_query):
    """Runs the generated SQL query against your local database file."""
    print(f"📊 [Step 3] Querying 'database.db' with: {sql_query}")
    try:
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute(sql_query)
        results = cursor.fetchall()
        conn.close()
        return results
    except sqlite3.Error as e:
        print(f"❌ SQLite Execution Error: {e}")
        return None

def run_master_pipeline(audio_file_name):
    print("=" * 60)
    print("🚀 STARTING VOICE2QUERY ALL-GEMINI PIPELINE")
    print("=" * 60)
    
    # 1. Speech to Text via Gemini
    transcript = transcribe_speech_with_gemini(audio_file_name)
    if not transcript: return
    print(f"📝 Transcribed Text: \"{transcript}\"\n")
    
    # 2. Text to SQL via Gemini
    sql = translate_text_to_sql(transcript)
    if not sql: return
    print(f"💻 Generated SQL Query: {sql}\n")
    
    # 3. Database Execution
    rows = execute_sql(sql)
    print("\n🎉 FINAL DATABASE RESULTS:")
    if rows is not None:
        if len(rows) == 0:
            print("No matching records found in your database.")
        for row in rows:
            print(row)
    print("=" * 60)

if __name__ == "__main__":
    # Ensure you have your spoken audio file sitting inside your project folder!
    sample_audio = "voice.mp3" 
    run_master_pipeline(sample_audio)