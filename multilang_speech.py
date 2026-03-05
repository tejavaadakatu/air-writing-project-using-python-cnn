import speech_recognition as sr
import pyautogui
import threading
import time
from googletrans import Translator

class MultiLanguageSpeech:
    def __init__(self):
        self.r = sr.Recognizer()
        self.mic = sr.Microphone()
        self.translator = Translator()
        self.listening = False
        self.current_language = "en-IN"  # Default to English (India)
        self.target_language = "en"      # Default target language
        
        # Supported languages for speech recognition
        self.supported_languages = {
            "English": "en-IN",
            "Telugu": "te-IN", 
            "Hindi": "hi-IN",
            "Tamil": "ta-IN",
            "Kannada": "kn-IN",
            "Malayalam": "ml-IN",
            "Bengali": "bn-IN",
            "Gujarati": "gu-IN",
            "Marathi": "mr-IN",
            "Punjabi": "pa-IN",
            "Urdu": "ur-IN"
        }
        
        # Language codes for translation
        self.translation_codes = {
            "English": "en",
            "Telugu": "te",
            "Hindi": "hi", 
            "Tamil": "ta",
            "Kannada": "kn",
            "Malayalam": "ml",
            "Bengali": "bn",
            "Gujarati": "gu",
            "Marathi": "mr",
            "Punjabi": "pa",
            "Urdu": "ur"
        }
    
    def set_language(self, language_name):
        """Set the speech recognition language"""
        if language_name in self.supported_languages:
            self.current_language = self.supported_languages[language_name]
            self.target_language = self.translation_codes[language_name]
            print(f"🌐 Language set to: {language_name} ({self.current_language})")
            return True
        return False
    
    def detect_language(self, text):
        """Detect the language of the recognized text"""
        try:
            detected = self.translator.detect(text)
            return detected.lang
        except:
            return "en"
    
    def translate_text(self, text, target_lang="en"):
        """Translate text to target language"""
        try:
            if target_lang == "auto":
                # Auto-detect and translate to native script
                detected_lang = self.detect_language(text)
                if detected_lang in self.translation_codes.values():
                    return text  # Already in native script
            
            translation = self.translator.translate(text, dest=target_lang)
            return translation.text
        except Exception as e:
            print(f"❌ Translation error: {e}")
            return text
    
    def speech_to_text_multilang(self, callback=None):
        """Enhanced speech recognition with multi-language support"""
        try:
            with self.mic as source:
                print(f"🎙️ Listening in {self.current_language}...")
                self.r.adjust_for_ambient_noise(source, duration=0.5)
            
            while self.listening:
                try:
                    with self.mic as source:
                        audio = self.r.listen(source, phrase_time_limit=5, timeout=1)
                    
                    # Recognize speech in the selected language
                    text = self.r.recognize_google(audio, language=self.current_language)
                    
                    if text:
                        text = text.strip()
                        print(f"🎤 Recognized ({self.current_language}): {text}")
                        
                        # Translate if needed
                        if self.target_language != "en":
                            translated = self.translate_text(text, self.target_language)
                            print(f"🌐 Translated to {self.target_language}: {translated}")
                            final_text = translated
                        else:
                            final_text = text
                        
                        # Type the text
                        try:
                            pyautogui.write(" " + final_text, interval=0.02)
                        except Exception as e:
                            print(f"❌ Typing error: {e}")
                        
                        # Call callback if provided
                        if callback:
                            callback(final_text, text)
                            
                except sr.UnknownValueError:
                    pass  # Couldn't understand audio
                except sr.RequestError as e:
                    print(f"❌ Speech recognition error: {e}")
                    time.sleep(1)
                except sr.WaitTimeoutError:
                    pass  # No speech detected
                except Exception as e:
                    print(f"❌ Error: {e}")
                    time.sleep(0.5)
                    
        except Exception as e:
            print(f"❌ Microphone error: {e}")
            self.listening = False
    
    def start_listening(self, callback=None):
        """Start listening in a separate thread"""
        if not self.listening:
            self.listening = True
            thread = threading.Thread(target=self.speech_to_text_multilang, args=(callback,), daemon=True)
            thread.start()
            return thread
        return None
    
    def stop_listening(self):
        """Stop listening"""
        self.listening = False
        print("🔇 Speech recognition stopped")

# Example usage
if __name__ == "__main__":
    speech = MultiLanguageSpeech()
    
    # Set to Telugu
    speech.set_language("Telugu")
    
    # Start listening
    print("Press Enter to start listening, 'q' to quit...")
    
    while True:
        user_input = input().strip().lower()
        
        if user_input == 'q':
            speech.stop_listening()
            break
        elif user_input == '':
            if not speech.listening:
                speech.start_listening()
                print("🎙️ Listening... Press Enter again to stop")
            else:
                speech.stop_listening()
        elif user_input.startswith('lang '):
            lang = user_input[5:].title()
            if speech.set_language(lang):
                print(f"✅ Language changed to {lang}")
            else:
                print(f"❌ Language {lang} not supported")
                print("Supported languages:", list(speech.supported_languages.keys()))