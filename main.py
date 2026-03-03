import os
import re
import google.generativeai as genai
from youtube_transcript_api import YouTubeTranscriptApi
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


def extract_video_id(url):
    """Extract video ID from YouTube URL."""
    patterns = [
        r'(?:v=|\/)([0-9A-Za-z_-]{11}).*',
        r'(?:youtu\.be\/)([0-9A-Za-z_-]{11})',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def get_transcript(video_url):
    """Fetch transcript from YouTube video."""
    video_id = extract_video_id(video_url)
    if not video_id:
        raise ValueError("Invalid YouTube URL")
    
    ytt_api = YouTubeTranscriptApi()
    transcript = ytt_api.fetch(video_id)
    return " ".join([snippet.text for snippet in transcript])


def summarize_video(video_url):
    """Summarize a YouTube video using Gemini."""
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY not found. Please add it to your .env file.")
    
    # 1. Get transcript
    print("Fetching transcript...")
    transcript = get_transcript(video_url)
    
    # 2. Configure Gemini
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-2.0-flash')
    
    # 3. Generate summary
    print("Generating summary...")
    prompt = f"""Summarize this YouTube video transcript in a clear, concise way. 
Include the main topics and key points:

{transcript}"""
    
    response = model.generate_content(prompt)
    return response.text


if __name__ == "__main__":
    video_url = input("Enter YouTube URL: ")
    try:
        summary = summarize_video(video_url)
        print("\n" + "=" * 50)
        print("SUMMARY")
        print("=" * 50)
        print(summary)
    except Exception as e:
        print(f"Error: {e}")
