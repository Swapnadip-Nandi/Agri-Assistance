"""
Translation utilities using Helsinki-NLP opus-mt models.
Supports bidirectional Hindi <-> English translation.
"""

from typing import Optional
from functools import lru_cache

from transformers import MarianMTModel, MarianTokenizer


class Translator:
    """
    Bidirectional translator for Hindi and English using Helsinki-NLP models.
    Models are cached after first load for performance.
    """
    
    def __init__(
        self,
        model_en_hi: str = "Helsinki-NLP/opus-mt-en-hi",
        model_hi_en: str = "Helsinki-NLP/opus-mt-hi-en"
    ):
        self.model_en_hi_name = model_en_hi
        self.model_hi_en_name = model_hi_en
        
        self._model_en_hi: Optional[MarianMTModel] = None
        self._tokenizer_en_hi: Optional[MarianTokenizer] = None
        
        self._model_hi_en: Optional[MarianMTModel] = None
        self._tokenizer_hi_en: Optional[MarianTokenizer] = None
    
    def _load_en_hi_model(self) -> None:
        """Lazy load English to Hindi model"""
        if self._model_en_hi is None:
            self._tokenizer_en_hi = MarianTokenizer.from_pretrained(self.model_en_hi_name)
            self._model_en_hi = MarianMTModel.from_pretrained(self.model_en_hi_name)
    
    def _load_hi_en_model(self) -> None:
        """Lazy load Hindi to English model"""
        if self._model_hi_en is None:
            self._tokenizer_hi_en = MarianTokenizer.from_pretrained(self.model_hi_en_name)
            self._model_hi_en = MarianMTModel.from_pretrained(self.model_hi_en_name)
    
    def translate_to_hindi(self, text: str, max_length: int = 512) -> str:
        """
        Translate English text to Hindi.
        
        Args:
            text: English text to translate
            max_length: Maximum length of translated text
            
        Returns:
            Translated Hindi text
        """
        self._load_en_hi_model()
        
        # Tokenize
        inputs = self._tokenizer_en_hi(
            text,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=max_length
        )
        
        # Translate
        translated = self._model_en_hi.generate(**inputs)
        
        # Decode
        result = self._tokenizer_en_hi.decode(translated[0], skip_special_tokens=True)
        return result
    
    def translate_to_english(self, text: str, max_length: int = 512) -> str:
        """
        Translate Hindi text to English.
        
        Args:
            text: Hindi text to translate
            max_length: Maximum length of translated text
            
        Returns:
            Translated English text
        """
        self._load_hi_en_model()
        
        # Tokenize
        inputs = self._tokenizer_hi_en(
            text,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=max_length
        )
        
        # Translate
        translated = self._model_hi_en.generate(**inputs)
        
        # Decode
        result = self._tokenizer_hi_en.decode(translated[0], skip_special_tokens=True)
        return result
    
    def detect_language(self, text: str) -> str:
        """
        Simple heuristic to detect if text is Hindi or English.
        Checks for presence of Devanagari characters.
        
        Args:
            text: Text to analyze
            
        Returns:
            'hi' for Hindi, 'en' for English
        """
        # Check for Devanagari Unicode range (U+0900 to U+097F)
        for char in text:
            if '\u0900' <= char <= '\u097F':
                return 'hi'
        return 'en'
    
    def auto_translate(self, text: str, target_lang: Optional[str] = None) -> str:
        """
        Automatically detect source language and translate.
        
        Args:
            text: Text to translate
            target_lang: Target language ('en' or 'hi'). If None, auto-detects and translates to opposite.
            
        Returns:
            Translated text
        """
        source_lang = self.detect_language(text)
        
        # Determine target
        if target_lang is None:
            target_lang = 'en' if source_lang == 'hi' else 'hi'
        
        # Translate if needed
        if source_lang == target_lang:
            return text  # No translation needed
        
        if target_lang == 'hi':
            return self.translate_to_hindi(text)
        else:
            return self.translate_to_english(text)


# Global translator instance
_global_translator: Optional[Translator] = None


def get_translator() -> Translator:
    """Get or create global translator instance"""
    global _global_translator
    if _global_translator is None:
        _global_translator = Translator()
    return _global_translator
