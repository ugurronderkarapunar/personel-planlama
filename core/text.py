"""Metin yardımcıları. Türkçe büyük harf dönüşümü (i -> İ, ı -> I) burada yapılır."""


def upper_tr(text: str) -> str:
    """Fazla boşlukları temizler ve Türkçe kurallarla BÜYÜK HARF yapar."""
    cleaned = " ".join(text.split())
    return cleaned.replace("i", "İ").replace("ı", "I").upper()
