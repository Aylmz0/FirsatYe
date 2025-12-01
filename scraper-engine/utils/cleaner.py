import re

class Cleaner:
    @staticmethod
    def clean_text(text: str) -> str:
        if not text:
            return ""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    @staticmethod
    def extract_discount(text: str) -> str:
        if not text:
            return ""
        # Extract percentage or amount (e.g., "%20", "50 TL")
        match = re.search(r'(%\d+|\d+\s?TL)', text, re.IGNORECASE)
        return match.group(1) if match else ""
