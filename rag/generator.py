"""
Generator Module
================
Google Gemini LLM integration for context-based answer generation.

Objective:
    - Generate answers using retrieved context
    - Support multiple modes (default, mark-based, quiz, flashcard, etc.)
    - Load prompt templates from files
    - Handle API errors gracefully
"""

import os
import time
from pathlib import Path
from typing import Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Prompt templates directory
PROMPTS_DIR = Path("prompts")

# Gemini model configuration
DEFAULT_MODEL = "gemini-2.5-flash"


def get_api_key() -> str:
    """
    Get Google API key from environment or Streamlit secrets.

    Checks in order:
    1. Environment variable GOOGLE_API_KEY
    2. Streamlit secrets
    """
    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        try:
            import streamlit as st
            api_key = st.secrets.get("GOOGLE_API_KEY")
        except Exception:
            pass

    if not api_key or api_key == "your_google_api_key_here":
        raise ValueError(
            "Google API key not found. Please set GOOGLE_API_KEY in your "
            ".env file or Streamlit secrets."
        )

    return api_key


def get_llm(
    temperature: float = 0.3,
    model: str = DEFAULT_MODEL,
) -> ChatGoogleGenerativeAI:
    """
    Create a Gemini LLM instance.

    Args:
        temperature: Creativity level (0.0 = deterministic, 1.0 = creative)
        model: Gemini model name

    Returns:
        ChatGoogleGenerativeAI instance
    """
    api_key = get_api_key()
    return ChatGoogleGenerativeAI(
        model=model,
        google_api_key=api_key,
        temperature=temperature,
        convert_system_message_to_human=True,
    )


def invoke_with_retry(llm, prompt: str, max_retries: int = 3):
    """
    Invoke the LLM with automatic retry on RESOURCE_EXHAUSTED (429) errors.

    Uses exponential backoff: waits 10s, then 20s, then 40s between retries.
    """
    for attempt in range(max_retries):
        try:
            response = llm.invoke(prompt)
            return response
        except Exception as e:
            error_str = str(e)
            if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                if attempt < max_retries - 1:
                    wait_time = 10 * (2 ** attempt)  # 10s, 20s, 40s
                    import streamlit as st
                    st.warning(
                        f"⏳ API rate limit hit. Retrying in {wait_time}s... "
                        f"(attempt {attempt + 2}/{max_retries})"
                    )
                    time.sleep(wait_time)
                else:
                    raise
            else:
                raise


def load_prompt_template(template_name: str) -> str:
    """
    Load a prompt template from the prompts directory.

    Args:
        template_name: Filename of the prompt template

    Returns:
        Template string content
    """
    template_path = PROMPTS_DIR / template_name
    if template_path.exists():
        return template_path.read_text(encoding="utf-8")

    # Fallback default prompts
    defaults = {
        "answer_prompt.txt": DEFAULT_ANSWER_PROMPT,
        "quiz_prompt.txt": DEFAULT_QUIZ_PROMPT,
        "flashcard_prompt.txt": DEFAULT_FLASHCARD_PROMPT,
    }
    return defaults.get(template_name, DEFAULT_ANSWER_PROMPT)


# ──────────────────────────────────────────────────────────────
# Answer Generation
# ──────────────────────────────────────────────────────────────

def generate_answer(
    query: str,
    context: str,
    mode: str = "default",
    subject: str = "",
) -> str:
    """
    Generate an answer using Gemini with retrieved context.

    Args:
        query: User's question
        context: Retrieved document context
        mode: Answer mode — 'default', '2-mark', '5-mark', '10-mark',
              'important-questions', 'short-notes'
        subject: Subject name for context

    Returns:
        Generated answer string
    """
    if not context:
        return (
            "❌ No relevant content found in the uploaded documents. "
            "Please make sure you've uploaded PDFs for this subject and "
            "try rephrasing your question."
        )

    # Select temperature based on mode
    temp_map = {
        "default": 0.3,
        "2-mark": 0.2,
        "5-mark": 0.3,
        "10-mark": 0.4,
        "important-questions": 0.3,
        "short-notes": 0.3,
    }
    temperature = temp_map.get(mode, 0.3)

    # Build the mode instruction
    mode_instructions = {
        "default": "Answer the question clearly and concisely.",
        "2-mark": (
            "Generate a 2-mark exam answer. Keep it brief (2-4 sentences). "
            "Include the key definition or concept only."
        ),
        "5-mark": (
            "Generate a 5-mark exam answer. Provide a structured answer with: "
            "definition, explanation, key points (3-4), and a brief example if applicable. "
            "Use bullet points or numbered lists."
        ),
        "10-mark": (
            "Generate a detailed 10-mark exam answer. Include: introduction/definition, "
            "detailed explanation, multiple key points (5-6), examples, diagrams description "
            "if applicable, advantages/disadvantages if relevant, and a conclusion. "
            "Use proper headings and structure."
        ),
        "important-questions": (
            "Based on the context, generate a list of 10-15 important exam questions "
            "that could be asked. Categorize them as 2-mark, 5-mark, and 10-mark questions. "
            "Focus on key concepts, definitions, comparisons, and applications."
        ),
        "short-notes": (
            "Generate concise short notes on the topic. Include: key definitions, "
            "important points, formulas (if any), and quick-reference summaries. "
            "Format with clear headings and bullet points."
        ),
    }

    mode_instruction = mode_instructions.get(mode, mode_instructions["default"])

    # Load and format the prompt
    template_str = load_prompt_template("answer_prompt.txt")
    prompt = PromptTemplate(
        template=template_str,
        input_variables=["context", "question", "mode_instruction", "subject"],
    )

    formatted_prompt = prompt.format(
        context=context,
        question=query,
        mode_instruction=mode_instruction,
        subject=subject,
    )

    # Generate response
    try:
        llm = get_llm(temperature=temperature)
        response = invoke_with_retry(llm, formatted_prompt)
        return response.content
    except Exception as e:
        return f"❌ Error generating response: {str(e)}"


# ──────────────────────────────────────────────────────────────
# Quiz Generation
# ──────────────────────────────────────────────────────────────

def generate_quiz(
    context: str,
    subject: str,
    topic: str = "",
    num_questions: int = 5,
) -> str:
    """
    Generate MCQ quiz questions from context.

    Args:
        context: Retrieved document context
        subject: Subject name
        topic: Specific topic (optional)
        num_questions: Number of questions to generate

    Returns:
        Formatted quiz string
    """
    if not context:
        return "❌ No content found. Please upload PDFs first."

    template_str = load_prompt_template("quiz_prompt.txt")
    prompt = PromptTemplate(
        template=template_str,
        input_variables=["context", "subject", "topic", "num_questions"],
    )

    formatted_prompt = prompt.format(
        context=context,
        subject=subject,
        topic=topic if topic else subject,
        num_questions=num_questions,
    )

    try:
        llm = get_llm(temperature=0.5)
        response = invoke_with_retry(llm, formatted_prompt)
        return response.content
    except Exception as e:
        return f"❌ Error generating quiz: {str(e)}"


# ──────────────────────────────────────────────────────────────
# Flashcard Generation
# ──────────────────────────────────────────────────────────────

def generate_flashcards(
    context: str,
    subject: str,
    topic: str = "",
    num_cards: int = 10,
) -> str:
    """
    Generate flashcards from context.

    Args:
        context: Retrieved document context
        subject: Subject name
        topic: Specific topic (optional)
        num_cards: Number of flashcards to generate

    Returns:
        Formatted flashcards string
    """
    if not context:
        return "❌ No content found. Please upload PDFs first."

    template_str = load_prompt_template("flashcard_prompt.txt")
    prompt = PromptTemplate(
        template=template_str,
        input_variables=["context", "subject", "topic", "num_cards"],
    )

    formatted_prompt = prompt.format(
        context=context,
        subject=subject,
        topic=topic if topic else subject,
        num_cards=num_cards,
    )

    try:
        llm = get_llm(temperature=0.4)
        response = invoke_with_retry(llm, formatted_prompt)
        return response.content
    except Exception as e:
        return f"❌ Error generating flashcards: {str(e)}"


# ──────────────────────────────────────────────────────────────
# Study Plan Generation
# ──────────────────────────────────────────────────────────────

def generate_study_plan(
    subjects: list,
    exam_date: str,
    hours_per_day: float,
    additional_notes: str = "",
) -> str:
    """
    Generate a study plan using Gemini.

    Args:
        subjects: List of subjects to study
        exam_date: Exam date string
        hours_per_day: Available study hours per day
        additional_notes: Any additional preferences

    Returns:
        Formatted study plan string
    """
    prompt_text = f"""You are an expert academic study planner. Create a detailed, 
day-by-day study plan based on the following information:

**Subjects:** {', '.join(subjects)}
**Exam Date:** {exam_date}
**Available Study Hours Per Day:** {hours_per_day} hours
**Additional Notes:** {additional_notes if additional_notes else 'None'}

Please create a comprehensive study plan that includes:

1. **Day-by-day schedule** with specific subjects and topics for each day
2. **Time allocation** for each subject based on difficulty and weightage
3. **Revision days** — allocate the last 20% of available days for revision
4. **Break schedule** — include short breaks and rest days
5. **Tips** for effective studying

Format the plan as a clear, structured schedule with dates, subjects, topics, 
and time slots. Use markdown tables where appropriate.

Important rules:
- Distribute subjects evenly
- Harder subjects should get more time
- Include at least 2 revision days before the exam
- Don't schedule more than the available hours per day
- Include variety (don't study the same subject all day)
"""

    try:
        llm = get_llm(temperature=0.6)
        response = invoke_with_retry(llm, prompt_text)
        return response.content
    except Exception as e:
        return f"❌ Error generating study plan: {str(e)}"


# ──────────────────────────────────────────────────────────────
# Default Prompt Templates (fallbacks)
# ──────────────────────────────────────────────────────────────

DEFAULT_ANSWER_PROMPT = """You are an expert academic assistant specializing in {subject}.
Use ONLY the following context from uploaded academic documents to answer the question.

CONTEXT:
{context}

MODE INSTRUCTION:
{mode_instruction}

QUESTION: {question}

RULES:
1. Answer ONLY based on the provided context. Do not use external knowledge.
2. If the context does not contain enough information, say so clearly.
3. Cite the source document and page number when possible.
4. Use clear academic language appropriate for university students.
5. Format your answer with proper markdown (headings, bullet points, bold text).

ANSWER:"""

DEFAULT_QUIZ_PROMPT = """You are an expert quiz generator for {subject}.
Based on the following academic content, generate exactly {num_questions} multiple-choice questions about {topic}.

CONTEXT:
{context}

RULES:
1. Each question must have exactly 4 options (A, B, C, D)
2. Only ONE option should be correct
3. Questions should test understanding, not just memorization
4. Include a mix of easy, medium, and hard questions
5. After all questions, provide an ANSWER KEY with brief explanations

FORMAT each question as:
**Q1.** [Question text]
- A) [Option A]
- B) [Option B]
- C) [Option C]
- D) [Option D]

After all questions, provide:
**ANSWER KEY:**
1. [Correct Letter] — [Brief explanation]
2. [Correct Letter] — [Brief explanation]
...

Generate the quiz now:"""

DEFAULT_FLASHCARD_PROMPT = """You are an expert flashcard creator for {subject}.
Based on the following academic content, generate exactly {num_cards} flashcards about {topic}.

CONTEXT:
{context}

RULES:
1. Each flashcard should have a clear QUESTION and a concise ANSWER
2. Questions should cover key concepts, definitions, and important facts
3. Answers should be brief but complete (2-4 sentences max)
4. Cover the most important and exam-relevant topics
5. Include a mix of definition, concept, and application questions

FORMAT each flashcard as:
**Card 1**
❓ **Q:** [Question]
✅ **A:** [Answer]

---

**Card 2**
❓ **Q:** [Question]
✅ **A:** [Answer]

---

Generate the flashcards now:"""
