"""
Multi-Language Speech Recognition Demo
Test script for Telugu, Hindi, and English speech recognition
"""

import speech_recognition as sr
from googletrans import Translator
import time

def test_multilang_speech():
    r = sr.Recognizer()
    mic = sr.Microphone()
    translator = Translator()
    
    # Test languages
    languages = {
        "English": "en-IN",
        "Telugu": "te-IN", 
        "Hindi": "hi-IN"
    }
    
    print("🎤 Multi-Language Speech Recognition Test")
    print("=" * 50)
    
    for lang_name, lang_code in languages.items():
        print(f"\n🌐 Testing {lang_name} ({lang_code})")
        print(f"Speak something in {lang_name} and press Enter...")
        input("Press Enter when ready...")
        
        try:
            with mic as source:
                print("🎙️ Calibrating...")
                r.adjust_for_ambient_noise(source, duration=1)
                print(f"🎙️ Listening for {lang_name}... (5 seconds)")
                
                audio = r.listen(source, phrase_time_limit=5)
                
            print("🤖 Processing...")
            text = r.recognize_google(audio, language=lang_code)
            
            print(f"✅ Recognized ({lang_name}): {text}")
            
            # Translate to English if not English
            if lang_code != "en-IN":
                try:
                    translation = translator.translate(text, dest='en')
                    print(f"🌐 English Translation: {translation.text}")
                except Exception as e:
                    print(f"❌ Translation failed: {e}")
            
        except sr.UnknownValueError:
            print("❌ Could not understand the audio")
        except sr.RequestError as e:
            print(f"❌ Recognition service error: {e}")
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print("-" * 30)
    
    print("\n✅ Multi-language test completed!")

if __name__ == "__main__":
    test_multilang_speech()