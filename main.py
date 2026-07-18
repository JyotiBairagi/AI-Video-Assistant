from dotenv import load_dotenv

from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarize import summarize, generate_title
from core.extractor import (
    extract_action_items,
    extract_key_decisions,
    extract_questions,
)
from core.rag_engine import build_rag_chain, ask_question

load_dotenv()


def run_pipeline(source: str, language: str = "english") -> dict:
    print("Starting AI Video Assistant...")

    # Process audio
    chunks = process_input(source)

    # Transcribe
    transcript = transcribe_all(chunks, language=language)

    print(f"Raw transcription (first 300 characters):\n{transcript[:300]}")

    # Generate outputs
    title = generate_title(transcript)
    summary = summarize(transcript)

    action_items = extract_action_items(transcript)
    key_decisions = extract_key_decisions(transcript)
    open_questions = extract_questions(transcript)

    # Build RAG
    rag_chain = build_rag_chain(transcript)

    return {
        "title": title,
        "transcript": transcript,
        "summary": summary,
        "action_items": action_items,
        "key_decisions": key_decisions,
        "open_questions": open_questions,
        "rag_chain": rag_chain,
    }


if __name__ == "__main__":

    source = input("Enter YouTube URL or local file path: ").strip()
    language = input("Language (english/hinglish): ").strip() or "english"

    result = run_pipeline(source, language)

    print("\n" + "=" * 60)
    print(f"Title:\n{result['title']}\n")

    print("Summary:")
    print(result["summary"])

    print("\nAction Items:")
    print(result["action_items"])

    print("\nKey Decisions:")
    print(result["key_decisions"])

    print("\nOpen Questions:")
    print(result["open_questions"])

    print("=" * 60)

    # Phase 2 - Chat with your meeting
    print("\nChat with your meeting (type 'exit' to quit)\n")

    rag_chain = result["rag_chain"]

    while True:
        question = input("You: ").strip()

        if question.lower() in ["exit", "quit", "q"]:
            print("Goodbye!")
            break

        if not question:
            continue

        answer = ask_question(rag_chain, question)

        print(f"\nAssistant: {answer}\n")