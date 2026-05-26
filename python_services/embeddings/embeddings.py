from typing import List


def create_text_embedding(text: str) -> List[float]:
    return [float(ord(char)) / 1000.0 for char in text[:64]]
