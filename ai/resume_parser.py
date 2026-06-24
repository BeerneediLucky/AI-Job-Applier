"""
📄 Resume Parser — Extract text from PDF and Word documents.
Uses PyMuPDF (fitz) for PDFs and python-docx for Word files.
"""

import re
from pathlib import Path
from typing import Optional

from utils.logger import setup_logger

logger = setup_logger("resume_parser")


def parse_resume(file_path: str) -> str:
    """
    Parse resume and extract text content.

    Args:
        file_path: Path to the resume file (PDF or DOCX)

    Returns:
        Extracted text content from the resume
    """
    path = Path(file_path)

    if not path.exists():
        logger.error(f"Resume file not found: {file_path}")
        raise FileNotFoundError(f"Resume not found: {file_path}")

    ext = path.suffix.lower()

    if ext == ".pdf":
        text = _parse_pdf(path)
    elif ext in (".docx", ".doc"):
        text = _parse_docx(path)
    elif ext == ".txt":
        text = path.read_text(encoding="utf-8")
    else:
        raise ValueError(f"Unsupported resume format: {ext}. Use PDF, DOCX, or TXT.")

    # Clean up the text
    text = _clean_text(text)
    logger.info(f"📄 Parsed resume: {path.name} ({len(text)} characters)")
    return text


def _parse_pdf(file_path: Path) -> str:
    """Extract text from PDF using PyMuPDF."""
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(str(file_path))
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        return text
    except ImportError:
        logger.error("PyMuPDF not installed. Run: pip install PyMuPDF")
        raise
    except Exception as e:
        logger.error(f"Failed to parse PDF: {e}")
        raise


def _parse_docx(file_path: Path) -> str:
    """Extract text from DOCX using python-docx."""
    try:
        from docx import Document

        doc = Document(str(file_path))
        text = "\n".join([para.text for para in doc.paragraphs if para.text.strip()])
        return text
    except ImportError:
        logger.error("python-docx not installed. Run: pip install python-docx")
        raise
    except Exception as e:
        logger.error(f"Failed to parse DOCX: {e}")
        raise


def _clean_text(text: str) -> str:
    """Clean and normalize extracted text."""
    # Remove excessive whitespace
    text = re.sub(r"\s+", " ", text)
    # Remove special characters but keep basic punctuation
    text = re.sub(r"[^\w\s.,;:!?@#&()\-/+]", "", text)
    return text.strip()


def extract_skills(resume_text: str) -> list[str]:
    """
    Extract potential skills from resume text using keyword matching.

    Args:
        resume_text: Text content of the resume

    Returns:
        List of identified skills
    """
    # Common tech skills to look for
    skill_keywords = [
        "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust",
        "sql", "nosql", "mongodb", "postgresql", "mysql", "redis",
        "react", "angular", "vue", "node.js", "django", "flask", "fastapi",
        "aws", "azure", "gcp", "docker", "kubernetes",
        "machine learning", "deep learning", "nlp", "computer vision",
        "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy",
        "git", "linux", "api", "rest", "graphql",
        "html", "css", "bootstrap", "tailwind",
        "agile", "scrum", "ci/cd", "devops",
        "data science", "data analysis", "data engineering",
        "power bi", "tableau", "excel",
    ]

    resume_lower = resume_text.lower()
    found_skills = []

    for skill in skill_keywords:
        if skill.lower() in resume_lower:
            found_skills.append(skill.title())

    logger.info(f"🧠 Found {len(found_skills)} skills in resume")
    return list(set(found_skills))