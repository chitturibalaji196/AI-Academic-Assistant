# 🎓 AI Academic Assistant

> A RAG-based (Retrieval-Augmented Generation) learning platform that helps students study smarter by interacting with their academic documents using AI.

[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![LangChain](https://img.shields.io/badge/LangChain-121212?style=for-the-badge)](https://langchain.com)
[![Google Gemini](https://img.shields.io/badge/Google_Gemini-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev)

---

## ✨ Features

### 💬 Academic Chat
- Ask questions from your uploaded notes
- Get answers **only from your documents** (no hallucination)
- Multiple answer modes: Default, 2-Mark, 5-Mark, 10-Mark
- Generate important questions and short notes
- Source document and page references

### 📝 Quiz Generator
- Generate MCQs from your study material
- Interactive quiz with answer selection
- Answer key with explanations
- Configurable number of questions (5-20)

### 🗂️ Flashcards
- Generate Q&A flashcards for revision
- Card navigation (Previous/Next/First/Last)
- Show/Hide answer toggle
- Progress tracking
- View all cards at once

### 📅 Study Planner
- AI-generated day-by-day study schedules
- Based on subjects, exam dates, and available hours
- Includes revision days and break schedules
- Download plan as markdown

### 📚 Subject Management
- Predefined subjects: AIML, DBMS, Hadoop, Computer Networks, Operating Systems
- Add custom subjects
- Per-subject document organization

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| **Python** | Core language |
| **Streamlit** | Web UI framework |
| **LangChain** | LLM orchestration |
| **ChromaDB** | Vector database |
| **Sentence Transformers** | Local embeddings (all-MiniLM-L6-v2) |
| **Google Gemini** | LLM for answer generation |
| **PyPDF** | PDF text extraction |

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10 or higher
- Google Gemini API key ([Get one free](https://aistudio.google.com/apikey))

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/AI_Academic_Assistant.git
   cd AI_Academic_Assistant
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure API key**
   
   Edit the `.env` file and add your Google Gemini API key:
   ```
   GOOGLE_API_KEY=your_actual_api_key_here
   ```

5. **Run the app**
   ```bash
   streamlit run app.py
   ```

6. **Open in browser**
   
   The app will open at `http://localhost:8501`

---

## 📁 Project Structure

```
AI_Academic_Assistant/
├── app.py                    # Main app — Home & Upload
├── pages/
│   ├── 1_Chat.py             # Academic Chat
│   ├── 2_Quiz_Generator.py   # Quiz Generator
│   ├── 3_Flashcards.py       # Flashcard Generator
│   └── 4_Study_Planner.py    # Study Planner
├── rag/
│   ├── pdf_loader.py         # PDF upload & text extraction
│   ├── text_splitter.py      # Text chunking
│   ├── embeddings.py         # Sentence Transformer embeddings
│   ├── vector_store.py       # ChromaDB integration
│   ├── retriever.py          # Semantic search
│   └── generator.py          # Gemini LLM generation
├── prompts/
│   ├── answer_prompt.txt     # Chat answer template
│   ├── quiz_prompt.txt       # Quiz generation template
│   └── flashcard_prompt.txt  # Flashcard generation template
├── utils/
│   └── helpers.py            # Shared utilities & CSS
├── uploads/                  # Uploaded PDFs (gitignored)
├── chroma_db/                # Vector database (gitignored)
├── .env                      # API keys (gitignored)
├── .streamlit/config.toml    # Streamlit theme
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

---

## 🌐 Deployment (Streamlit Cloud)

1. Push your code to GitHub (make sure `.env` is gitignored)
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repository
4. Set the main file path to `app.py`
5. Add your API key in **Settings → Secrets**:
   ```toml
   GOOGLE_API_KEY = "your_api_key_here"
   ```
6. Deploy!

> **Note**: Streamlit Cloud has an ephemeral filesystem. Uploaded files and the ChromaDB index will be rebuilt each session. For persistent storage, consider using a cloud-hosted vector database.

---

## 🔧 Common Issues & Fixes

| Issue | Solution |
|---|---|
| `GOOGLE_API_KEY not found` | Add your key to `.env` or Streamlit secrets |
| Slow first load | The embedding model (~80MB) downloads on first run |
| Empty PDF extraction | The PDF may be scanned/image-based (OCR not supported) |
| ChromaDB errors | Delete the `chroma_db/` folder and re-process documents |
| Import errors | Ensure all dependencies are installed: `pip install -r requirements.txt` |

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

<div align="center">
  <p>Built with ❤️ using Streamlit, LangChain, ChromaDB & Google Gemini</p>
  <p><strong>AI Academic Assistant</strong> — Your Smart Study Companion</p>
</div>
