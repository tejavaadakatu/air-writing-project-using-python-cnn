 
import pyautogui
import time
import subprocess


def windows_voice_typing():
    """Use Windows Voice Typing - it works for you!"""
    
    print("📝 Opening Notepad...")
    subprocess.Popen(['notepad.exe'])
    time.sleep(2)
    
    # Focus Notepad
    notepad_windows = pyautogui.getWindowsWithTitle('Notepad')
    if notepad_windows:
        notepad = notepad_windows[0]
        notepad.maximize()
        notepad.activate()
        time.sleep(1)
        pyautogui.click(notepad.center)
        time.sleep(1)
    
    # Activate Windows Voice Typing
    print("🎤 Activating Windows Voice Typing...")
    pyautogui.hotkey('win', 'h')
    
    print("\n✅ VOICE TYPING ACTIVE!")
    print("🗣️ START SPEAKING NOW")
    print("ℹ️ The microphone icon is normal - just ignore it")
    print("🛑 Press Win+H to stop\n")
    
    # Keep running
    input("Press Enter when done speaking...")


if __name__ == "__main__":
    print("🎤 WINDOWS VOICE TYPING")
    print("Starting in 3 seconds...\n")
    time.sleep(3)
    windows_voice_typing()
