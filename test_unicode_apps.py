import subprocess
import pyperclip
import pyautogui
import time

def test_unicode_apps():
    """Test which apps support Telugu/Hindi text"""
    
    test_texts = {
        "Telugu": "నమస్కారం తెలుగు",
        "Hindi": "नमस्ते हिंदी", 
        "English": "Hello English"
    }
    
    print("🧪 Testing Unicode support in different apps...")
    
    # Test apps
    apps = {
        "Notepad": "notepad.exe",
        "WordPad": "write.exe", 
        "VS Code": "code"
    }
    
    for app_name, app_cmd in apps.items():
        print(f"\n📝 Testing {app_name}...")
        try:
            # Open app
            if app_name == "VS Code":
                subprocess.Popen([app_cmd, "--new-window"])
            else:
                subprocess.Popen([app_cmd])
            
            time.sleep(2)
            
            # Test each language
            for lang, text in test_texts.items():
                print(f"  Testing {lang}: {text}")
                pyperclip.copy(text)
                pyautogui.hotkey('ctrl', 'v')
                pyautogui.press('enter')
                time.sleep(0.5)
                
        except Exception as e:
            print(f"  ❌ {app_name} failed: {e}")
    
    print("\n✅ Manual check required - see which app displays text correctly")

if __name__ == "__main__":
    test_unicode_apps()