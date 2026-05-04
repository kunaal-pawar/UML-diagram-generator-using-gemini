"""
Text Utilities — Text preprocessing helpers.
"""

import re
from typing import List


class TextPreprocessor:
    """Clean and normalize input text before parsing."""

    @staticmethod
    def preprocess(text: str) -> str:
        """Clean input text for NLP processing."""
        if not text:
            return ""

        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)

        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s.,;:!?\-\'\"()/]', '', text)

        # Normalize quotes
        text = text.replace('\u201c', '"').replace('\u201d', '"')
        text = text.replace('\u2018', "'").replace('\u2019', "'")

        # Ensure sentences end with period
        text = text.strip()
        if text and text[-1] not in '.!?':
            text += '.'

        return text

    @staticmethod
    def extract_system_name(text: str) -> str:
        """Try to extract the system name from the text."""
        lower = text.lower()

        # Pattern: "The X System"
        match = re.search(r'the\s+(\w+(?:\s+\w+)?)\s+system', lower)
        if match:
            return match.group(1).title() + " System"

        # Pattern: "X application/platform/project"
        match = re.search(r'(\w+(?:\s+\w+)?)\s+(?:application|platform|project|app)', lower)
        if match:
            return match.group(1).title()

        # Pattern: "System manages X and Y"
        match = re.search(r'system\s+(?:manages?|handles?|processes?)\s+(\w+)', lower)
        if match:
            return match.group(1).title() + " System"

        return "System"

    @staticmethod
    def split_paragraphs(text: str) -> List[str]:
        """Split text into paragraphs."""
        paragraphs = re.split(r'\n\s*\n|\r\n\s*\r\n', text)
        return [p.strip() for p in paragraphs if p.strip()]
