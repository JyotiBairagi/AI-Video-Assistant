from utils.audio_processor import process_input
from core.transcriber import transcribe_all

# YouTube URL or local WAV/MP3 file
source = "https://www.youtube.com/shorts/Bp5rctNrxqM"

print("=" * 60)
print("Preparing audio...")
print("=" * 60)

chunks = process_input(source)

print(f"\nGenerated {len(chunks)} chunk(s)\n")

print("=" * 60)
print("Testing Sarvam AI Transcription...")
print("=" * 60)

transcript = transcribe_all(
    chunks,
    language="hinglish"      # Uses Sarvam AI
)

print("\n" + "=" * 60)
print("TRANSCRIPT")
print("=" * 60)
print(transcript)