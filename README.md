# 🎬 AI Video Assistant

An AI-powered video analysis assistant that transforms long videos, YouTube lectures, and audio recordings into **summaries, action items, key decisions, and an interactive Q&A experience**.

Built using **Generative AI, Speech-to-Text, LangChain, RAG, and Vector Search**, this project allows users to understand video content without watching the entire video.

---

## 🚀 Overview

AI Video Assistant follows an end-to-end AI pipeline:

1. Extract audio from YouTube videos or local files
2. Convert audio into optimized chunks
3. Transcribe speech using Whisper or Sarvam AI
4. Generate intelligent summaries using Mistral AI
5. Extract important decisions and action items
6. Store transcript embeddings in ChromaDB
7. Ask questions about the video using RAG

---

# ✨ Features

## 🎧 Intelligent Audio Processing

- Download audio directly from YouTube
- Support local audio files
- Automatic audio conversion to WAV
- Split long audio into smaller chunks for processing

---

## 🗣️ AI Speech Recognition

Supports multiple transcription engines:

### OpenAI Whisper
- Local speech-to-text model
- Suitable for English videos
- Privacy-friendly processing

### Sarvam AI
- Indian language support
- Hinglish transcription
- Speech translation capabilities

---

## 🧠 Generative AI Processing

Powered by **Mistral AI**:

### Automatic Content Understanding

Generates:

✅ Professional video title  
✅ Meeting-style summary  
✅ Important discussion points  
✅ Action items  
✅ Key decisions  

---

## 🔍 Chat With Your Video (RAG)

The project uses Retrieval Augmented Generation:

Pipeline:


Transcript
|
↓
Text Chunking
|
↓
HuggingFace Embeddings
|
↓
Chroma Vector Database
|
↓
Retriever
|
↓
Mistral AI
|
↓
Answer User Questions


Example:


Question:
"What were the main points discussed?"

Answer:
"The speaker explained DSA learning strategies,
problem-solving patterns, and consistent practice."


---

# 🏗️ Architecture

             User Input
                 |
    -----------------------------
    |                           |
YouTube URL                Local Audio
    |
    ↓
Audio Processor
|
↓
Audio Chunking
|
↓
Speech Recognition
(Whisper / Sarvam AI)
|
↓
Transcript
|
|

| |
↓ ↓
Mistral AI RAG Pipeline
Summary ChromaDB
Extraction Q&A System


---

# 📂 Project Structure


AI-Video-Assistant
│
├── main.py # Main pipeline execution
├── app.py # Application interface
├── test.py # Testing scripts
├── requirements.txt # Dependencies
├── .env # API keys (ignored)
│
├── core/
│ ├── transcriber.py # Whisper/Sarvam transcription
│ ├── summarize.py # AI summarization
│ ├── extractor.py # Action items & decisions
│ ├── vector_store.py # Chroma vector database
│ └── rag_engine.py # Question answering pipeline
│
├── utils/
│ └── audio_processor.py # Audio downloading and processing
│
└── vector_db/ # Generated embeddings database


---

# 🛠️ Tech Stack

### Programming Language
- Python

### AI & LLM
- Mistral AI
- OpenAI Whisper
- Sarvam AI

### Frameworks
- LangChain
- LangChain Expression Language (LCEL)

### Vector Database
- ChromaDB

### Embeddings
- HuggingFace Sentence Transformers

### Audio Processing
- yt-dlp
- pydub
- FFmpeg

---

# ⚙️ Installation

## Clone Repository

```bash
git clone https://github.com/your-username/AI-Video-Assistant.git

cd AI-Video-Assistant
Create Virtual Environment
python -m venv .venv

Activate:

Windows
.venv\Scripts\activate
Install Dependencies

Using pip:

pip install -r requirements.txt

Using uv:

uv pip install -r requirements.txt
🔑 Environment Setup

Create a .env file:

MISTRAL_API_KEY=your_mistral_api_key

SARVAM_API_KEY=your_sarvam_api_key

WHISPER_MODEL=small

SARVAM_STT_MODEL=saaras:v2.5
▶️ Running the Application

Start the assistant:

python main.py

Provide:

Enter YouTube URL or local file path:

Example:

https://youtube.com/watch?v=example

Choose language:

english

or

hinglish
📌 Example Output
Generated Title
How To Master DSA Concepts
Summary
• Focus on understanding patterns instead of memorizing code
• Practice problems consistently
• Build strong fundamentals
Action Items
• Solve daily DSA problems
• Revise important patterns
Key Decisions
• Follow a structured learning approach
🔮 Future Enhancements
🌐 Streamlit Web Interface
📹 Video upload support
👥 Speaker identification
🌍 More language support
☁️ Cloud deployment
🔐 User authentication
📱 Mobile application
👨‍💻 Author

Jyoti Bairagi

B.Tech Computer Science Student

Interested in:

Generative AI
Machine Learning
Full Stack Development
AI Agent Systems
⭐ Support

If you like this project, consider giving it a ⭐ on GitHub.


This version is more suitable for a **resume/project showcase repository** because it highlights:
- AI architecture
- RAG workflow
- GenAI skills
- Tech stack
- Future scope

Before pushing, also ensure your `.env`, `downloads/`, `vector_db/
