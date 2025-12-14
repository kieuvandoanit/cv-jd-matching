"""
Text processing utilities.
"""
import re
from typing import List


def clean_text(text: str) -> str:
    """
    Clean and normalize text.

    Args:
        text: Raw text

    Returns:
        Cleaned text
    """
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)

    # Remove special characters but keep useful ones
    text = re.sub(r'[^\w\s\.\,\-\+\#\(\)]', '', text)

    # Strip
    text = text.strip()

    return text


def split_into_sentences(text: str) -> List[str]:
    """
    Split text into sentences.

    Args:
        text: Input text

    Returns:
        List of sentences
    """
    # Simple sentence splitting
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    return sentences


def tokenize(text: str) -> List[str]:
    """
    Simple word tokenization.

    Args:
        text: Input text

    Returns:
        List of tokens
    """
    # Split by whitespace
    tokens = text.split()
    return tokens


def extract_email(text: str) -> List[str]:
    """Extract email addresses from text."""
    pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    return re.findall(pattern, text)


def extract_phone(text: str) -> List[str]:
    """Extract phone numbers from text."""
    pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
    return re.findall(pattern, text)


def normalize_skill_text(skill: str) -> str:
    """
    Normalize skill text for better matching.

    Args:
        skill: Skill text

    Returns:
        Normalized skill text
    """
    # Lowercase
    skill = skill.lower()

    # Remove extra spaces
    skill = re.sub(r'\s+', ' ', skill)

    # Remove special chars
    skill = re.sub(r'[^\w\s\+\#\.]', '', skill)

    return skill.strip()


def calculate_text_similarity(text1: str, text2: str) -> float:
    """
    Calculate simple Jaccard similarity between two texts.

    Args:
        text1: First text
        text2: Second text

    Returns:
        Similarity score (0-1)
    """
    tokens1 = set(tokenize(text1.lower()))
    tokens2 = set(tokenize(text2.lower()))

    if not tokens1 or not tokens2:
        return 0.0

    intersection = tokens1.intersection(tokens2)
    union = tokens1.union(tokens2)

    return len(intersection) / len(union) if union else 0.0

