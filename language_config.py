"""
Language Configuration for Multi-Language Speech Recognition
Supports major Indian languages and international languages
"""

# Complete language mapping for speech recognition
SPEECH_LANGUAGES = {
    # Indian Languages
    "Telugu": "te-IN",
    "Hindi": "hi-IN", 
    "Tamil": "ta-IN",
    "Kannada": "kn-IN",
    "Malayalam": "ml-IN",
    "Bengali": "bn-IN",
    "Gujarati": "gu-IN",
    "Marathi": "mr-IN",
    "Punjabi": "pa-IN",
    "Urdu": "ur-IN",
    "Odia": "or-IN",
    "Assamese": "as-IN",
    
    # English variants
    "English (India)": "en-IN",
    "English (US)": "en-US",
    "English (UK)": "en-GB",
    
    # International Languages
    "Spanish": "es-ES",
    "French": "fr-FR",
    "German": "de-DE",
    "Italian": "it-IT",
    "Portuguese": "pt-PT",
    "Russian": "ru-RU",
    "Japanese": "ja-JP",
    "Korean": "ko-KR",
    "Chinese (Mandarin)": "zh-CN",
    "Arabic": "ar-SA"
}

# Translation language codes
TRANSLATION_CODES = {
    # Indian Languages
    "Telugu": "te",
    "Hindi": "hi",
    "Tamil": "ta", 
    "Kannada": "kn",
    "Malayalam": "ml",
    "Bengali": "bn",
    "Gujarati": "gu",
    "Marathi": "mr",
    "Punjabi": "pa",
    "Urdu": "ur",
    "Odia": "or",
    "Assamese": "as",
    
    # English
    "English (India)": "en",
    "English (US)": "en",
    "English (UK)": "en",
    
    # International
    "Spanish": "es",
    "French": "fr", 
    "German": "de",
    "Italian": "it",
    "Portuguese": "pt",
    "Russian": "ru",
    "Japanese": "ja",
    "Korean": "ko",
    "Chinese (Mandarin)": "zh",
    "Arabic": "ar"
}

# Keyboard shortcuts for quick language switching
LANGUAGE_SHORTCUTS = {
    "t": "Telugu",
    "h": "Hindi",
    "e": "English (India)",
    "m": "Tamil",
    "k": "Kannada",
    "b": "Bengali",
    "g": "Gujarati",
    "u": "Urdu"
}

# Language display names and native scripts
LANGUAGE_DISPLAY = {
    "Telugu": "తెలుగు",
    "Hindi": "हिन्दी", 
    "Tamil": "தமிழ்",
    "Kannada": "ಕನ್ನಡ",
    "Malayalam": "മലയാളം",
    "Bengali": "বাংলা",
    "Gujarati": "ગુજરાતી",
    "Marathi": "मराठी",
    "Punjabi": "ਪੰਜਾਬੀ",
    "Urdu": "اردو",
    "English (India)": "English"
}

def get_language_info(language_name):
    """Get complete language information"""
    return {
        "name": language_name,
        "speech_code": SPEECH_LANGUAGES.get(language_name),
        "translation_code": TRANSLATION_CODES.get(language_name),
        "display_name": LANGUAGE_DISPLAY.get(language_name, language_name),
        "shortcut": next((k for k, v in LANGUAGE_SHORTCUTS.items() if v == language_name), None)
    }

def get_supported_languages():
    """Get list of all supported languages"""
    return list(SPEECH_LANGUAGES.keys())

def get_indian_languages():
    """Get list of Indian languages only"""
    indian_langs = ["Telugu", "Hindi", "Tamil", "Kannada", "Malayalam", 
                   "Bengali", "Gujarati", "Marathi", "Punjabi", "Urdu", 
                   "Odia", "Assamese", "English (India)"]
    return indian_langs