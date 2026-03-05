import cv2
import numpy as np
import HandTrackingModule as htm
import keyboard
import pygame
import time
import google.generativeai as genai
from PIL import Image, ImageDraw, ImageFont
import pyautogui
import platform
import subprocess
import os
import threading
import speech_recognition as sr
from googletrans import Translator
import pyperclip

# For window minimize functionality
try:
    import win32gui
    import win32con

    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False
    print("⚠️ win32gui not installed. Install with: pip install pywin32")

# ==================== GLOBAL STATE ====================
recognized_text = ""
canvas_history = []

# Gesture control state
hold_start = None
hold_count_sent = None
last_count_sent = None
gesture_mode = False
gesture_toggle_ready = True
scroll_mode = 'medium'
last_action_time = 0
action_cooldown = 1.5

# Cursor control state
cursor_mode = False
cursor_toggle_ready = True
prev_cursor_x, prev_cursor_y = 0, 0
click_ready = True
right_click_ready = True

# Drawing toggle state
drawing_enabled = True  # Start with drawing ON by default
drawing_toggle_ready = True

# Text box display toggle state
text_box_enabled = False  # Start with text box OFF by default
text_box_toggle_ready = True
text_scroll_offset = 0  # For scrolling through text
text_scroll_ready = True

# Translation state
translation_enabled = False
translation_toggle_ready = True
translation_target_lang = "en"  # Default to English
language_dropdown_open = False
language_dropdown_toggle_ready = True
selected_language_index = 0
language_list = ["English", "Hindi", "Telugu"]
language_dropdown_hover_index = 0
language_dropdown_scroll_offset = 0
max_visible_languages = 3
mouse_click_ready = True

# Application state
app_states = {
    'notepad': None,
    'explorer': None
}

# Window handle for minimize
opencv_window_handle = None

# ==================== GEMINI CONFIG ====================
GEMINI_API_KEY = "AIzaSyDqX1f-rpLOBRLbWKlw-s3VQ7sPEenlKCw"
genai.configure(api_key=GEMINI_API_KEY)
model_gemini = genai.GenerativeModel('models/gemini-2.5-flash')
last_request_time = 0
MIN_REQUEST_INTERVAL = 4

# ==================== SPEECH TO TEXT CONFIG ====================
listening = False
listening_toggle_ready = True
stt_thread = None
r = sr.Recognizer()
mic = sr.Microphone()
translator = Translator()

# Multi-language support
current_speech_language = "en-IN"  # Default to English (India)
target_language = "en"  # Default target language
language_toggle_ready = True

# Supported languages for speech recognition
supported_languages = {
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
translation_codes = {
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

current_language_name = "English"  # Default language name


def translate_with_gemini(text, target_lang="English"):
    """Translate text using Gemini API"""
    try:
        if not text or len(text.strip()) == 0:
            return text

        prompt = f"Translate the following text to {target_lang}. Only provide the translation, nothing else:\n\n{text}"
        response = model_gemini.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"Translation error: {e}")
        return text


def speech_to_text_loop():
    """
    Enhanced multi-language speech-to-text loop.
    Recognizes speech directly in the selected language.
    """
    global listening, recognized_text, current_speech_language, target_language, current_language_name
    try:
        with mic as source:
            print(f"🎙️ Calibrating microphone for {current_language_name}...")
            r.adjust_for_ambient_noise(source, duration=0.7)
            print(f"🎙️ Ready! Speaking in {current_language_name} ({current_speech_language})")
    except Exception as e:
        print(f"❌ Microphone error: {e}")
        listening = False
        return

    while listening:
        try:
            with mic as source:
                print(f"🎙️ Listening in {current_language_name}...")
                audio = r.listen(source, phrase_time_limit=8)

            # Recognize speech directly in the selected language
            text = r.recognize_google(audio, language=current_speech_language)
            if text:
                text = text.strip()
                print(f"🎤 Recognized ({current_language_name}): {text}")

                # Use the recognized text directly in the selected language
                final_text = text

                # Append to on-screen recognized_text
                recognized_text += " " + final_text

                # Type into currently focused window
                try:
                    # Use clipboard for Unicode text
                    pyperclip.copy(final_text)
                    time.sleep(0.1)
                    pyautogui.hotkey('ctrl', 'v')
                    print(f"✅ Pasted: {final_text}")
                except Exception as e:
                    print(f"❌ Paste error: {e}")
                    print("Make sure WordPad/text editor is focused")

        except sr.UnknownValueError:
            print("🤔 Could not understand audio")
        except sr.RequestError as e:
            print(f"❌ STT API error: {e}")
            time.sleep(1)
        except Exception as e:
            print(f"❌ STT error: {e}")
            time.sleep(0.5)


# ========== HANDWRITING RECOGNITION ==========
def recognize_with_gemini(image_array, recognition_mode="alphabet"):
    global last_request_time
    try:
        time_since_last = time.time() - last_request_time
        if time_since_last < MIN_REQUEST_INTERVAL:
            time.sleep(MIN_REQUEST_INTERVAL - time_since_last)

        pil_img = Image.fromarray(cv2.cvtColor(image_array, cv2.COLOR_BGR2RGB))

        if recognition_mode == "alphabet":
            prompt = "Look at this handwritten character. Reply with ONLY one letter (a-z). Just the single letter, nothing else."
        elif recognition_mode == "number":
            prompt = "Look at this handwritten number. Reply with ONLY the full number (can be multiple digits). Just the number, nothing else."
        elif recognition_mode == "word":
            prompt = "Look at this handwritten word. Reply with ONLY the complete word you see. Just the word, nothing else."
        else:
            prompt = "Look at this handwritten text. Reply with what you see."

        response = model_gemini.generate_content([prompt, pil_img])
        last_request_time = time.time()
        result = response.text.strip().lower()
        return result if result else "?"
    except Exception as e:
        print(f"❌ Gemini Error: {str(e)}")
        return "?"


# ========== APP MANAGEMENT ==========
def close_app(app_name):
    try:
        if app_name == 'notepad':
            if app_states['notepad'] and app_states['notepad'].poll() is None:
                app_states['notepad'].terminate()
                app_states['notepad'] = None
                print("❌ Notepad closed!")
        elif app_name == 'explorer':
            pyautogui.hotkey('alt', 'f4')
            time.sleep(0.3)
            app_states['explorer'] = None
            print("❌ Explorer closed!")
    except Exception as e:
        print(f"Close failed for {app_name}: {e}")


def toggle_app(count):
    """
    1 finger: toggle WordPad
    2 fingers: Open Chrome
    3 fingers: toggle Explorer
    """
    if count == 1:
        if app_states['notepad'] is None or app_states['notepad'].poll() is not None:
            # Use WordPad instead of Notepad for better Unicode support
            try:
                app_states['notepad'] = subprocess.Popen(["write.exe"])  # WordPad
                print("🗒️ WordPad opened (better Unicode support)!")
            except:
                app_states['notepad'] = subprocess.Popen(["notepad.exe"])
                print("🖊️ Notepad opened!")
        else:
            close_app('notepad')

    elif count == 2:
        try:
            if platform.system() == "Windows":
                chrome_paths = [
                    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
                    "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
                    os.path.expanduser("~\\AppData\\Local\\Google\\Chrome\\Application\\chrome.exe")
                ]
                chrome_opened = False
                for path in chrome_paths:
                    if os.path.exists(path):
                        subprocess.Popen([path])
                        print("🌐 Chrome opened!")
                        chrome_opened = True
                        break
                if not chrome_opened:
                    print("❌ Chrome not found.")
            elif platform.system() == "Darwin":
                subprocess.Popen(["open", "-a", "Google Chrome"])
                print("🌐 Chrome opened!")
            else:
                subprocess.Popen(["google-chrome"])
                print("🌐 Chrome opened!")
        except Exception as e:
            print(f"❌ Chrome open failed: {e}")

    elif count == 3:
        if app_states['explorer'] is None:
            if platform.system() == "Windows":
                app_states['explorer'] = subprocess.Popen(["explorer.exe", "."])
            else:
                app_states['explorer'] = subprocess.Popen(["xdg-open", "."])
            time.sleep(0.5)
            print("📁 Explorer opened!")
        else:
            close_app('explorer')


def close_with_thumb(fingers, lmList):
    """Close active TAB when only thumb is up - ONLY IN GESTURE MODE"""
    if fingers == [1, 0, 0, 0, 0] and len(lmList) > 0:
        pyautogui.hotkey('ctrl', 'w')
        print("👍❌ THUMB CLOSE - Tab closed!")
        time.sleep(0.8)
        return True
    return False


def process_cursor_control(img, lmList, detector, fingers):
    global cursor_mode, cursor_toggle_ready, prev_cursor_x, prev_cursor_y
    global click_ready, right_click_ready

    # Toggle cursor mode with 'C' key
    if keyboard.is_pressed('c') and cursor_toggle_ready:
        cursor_mode = not cursor_mode
        cursor_toggle_ready = False
        print(f"🖱️ CURSOR MODE: {'ON' if cursor_mode else 'OFF'}")
        if cursor_mode:
            print("   (Gesture mode auto-disabled)")
        time.sleep(0.2)
    elif not keyboard.is_pressed('c'):
        cursor_toggle_ready = True

    if not cursor_mode or len(lmList) == 0:
        return img

    # Get screen dimensions
    screen_width, screen_height = pyautogui.size()
    cam_height, cam_width = img.shape[:2]

    # Use index finger tip (landmark 8) for cursor
    index_x, index_y = lmList[8][1], lmList[8][2]

    # Maximum speed
    pyautogui.FAILSAFE = False
    pyautogui.PAUSE = 0
    pyautogui.MINIMUM_DURATION = 0
    pyautogui.MINIMUM_SLEEP = 0

    # Define tracking area
    margin = 80

    # Correct mapping - hand left = cursor left, hand right = cursor right
    screen_x = np.interp(index_x, [margin, cam_width - margin], [0, screen_width])
    screen_y = np.interp(index_y, [margin, cam_height - margin], [0, screen_height])

    screen_x = int(screen_x)
    screen_y = int(screen_y)

    # Clamp to screen bounds
    screen_x = max(0, min(screen_width - 1, screen_x))
    screen_y = max(0, min(screen_height - 1, screen_y))

    pyautogui.moveTo(screen_x, screen_y, duration=0, _pause=False)

    # Click detection
    if len(lmList) >= 9:
        thumb_x, thumb_y = lmList[4][1], lmList[4][2]
        distance_thumb_index = np.sqrt((thumb_x - index_x) ** 2 + (thumb_y - index_y) ** 2)

        # Left Clickro
        if distance_thumb_index < 35 and click_ready:
            pyautogui.click(duration=0, _pause=False)
            cv2.putText(img, "CLICK!", (index_x + 20, index_y - 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            click_ready = False
            print("🖱️ Click!")
        elif distance_thumb_index > 50:
            click_ready = True

        # Right Click
        if len(lmList) >= 13:
            middle_x, middle_y = lmList[12][1], lmList[12][2]
            distance_middle_index = np.sqrt((middle_x - index_x) ** 2 + (middle_y - index_y) ** 2)

            if distance_middle_index < 35 and right_click_ready and distance_thumb_index > 50:
                pyautogui.rightClick(duration=0, _pause=False)
                cv2.putText(img, "RIGHT!", (index_x + 20, index_y + 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2)
                right_click_ready = False
                print("🖱️ Right Click!")
            elif distance_middle_index > 50:
                right_click_ready = True

    # Visual feedback
    cv2.circle(img, (index_x, index_y), 12, (255, 0, 255), cv2.FILLED)
    cv2.circle(img, (index_x, index_y), 18, (255, 255, 0), 2)
    cv2.putText(img, f"({screen_x},{screen_y})", (index_x + 25, index_y - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

    return img


# ========== GESTURE PROCESSING ==========
def process_gestures(img, lmList, detector):
    global hold_start, hold_count_sent, last_count_sent, gesture_mode, gesture_toggle_ready
    global scroll_mode, last_action_time, action_cooldown, cursor_mode

    # Disable PyAutoGUI fail-safe for gestures
    pyautogui.FAILSAFE = False

    current_time = time.time()

    # Gesture mode toggle (auto-disable if cursor mode is on)
    if keyboard.is_pressed('g') and gesture_toggle_ready:
        if not cursor_mode:
            gesture_mode = not gesture_mode
            gesture_toggle_ready = False
            print(f"🎯 GESTURE MODE: {'ON' if gesture_mode else 'OFF'}")
        else:
            print("⚠️ Disable cursor mode first (press C)")
            gesture_toggle_ready = False
    elif not keyboard.is_pressed('g'):
        gesture_toggle_ready = True

    # Auto-disable gesture mode if cursor mode is on
    if cursor_mode and gesture_mode:
        gesture_mode = False

    # Scroll mode selection
    if keyboard.is_pressed('1'):
        scroll_mode = 'slow'
        print("🐌 SCROLL MODE: SLOW")
        time.sleep(0.3)
    if keyboard.is_pressed('2'):
        scroll_mode = 'medium'
        print("⚡ SCROLL MODE: MEDIUM")
        time.sleep(0.3)
    if keyboard.is_pressed('3'):
        scroll_mode = 'fast'
        print("🚀 SCROLL MODE: FAST")
        time.sleep(0.3)

    # Finger detection
    if len(lmList) == 0:
        fingers = [0, 0, 0, 0, 0]
        count = 0
        hold_start = None
        hold_count_sent = None
    else:
        fingers = detector.fingersUp()
        count = sum(1 for f in fingers if f == 1)

        # Thumb close only in gesture mode
        if gesture_mode and fingers == [1, 0, 0, 0, 0]:
            if current_time - last_action_time > 1.0:
                if close_with_thumb(fingers, lmList):
                    last_action_time = current_time

    # Scrolling (4 or 5 fingers)
    scroll_amounts = {'slow': 10, 'medium': 35, 'fast': 100}
    scroll_amount = scroll_amounts[scroll_mode]

    if count == 4 and current_time - last_action_time > 0.2:
        cv2.putText(img, f'↑ SCROLL {scroll_mode.upper()} x{scroll_amount}', (10, 230),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        pyautogui.scroll(scroll_amount)
        last_action_time = current_time
    elif count == 5 and current_time - last_action_time > 0.2:
        cv2.putText(img, f'↓ SCROLL {scroll_mode.upper()} x{scroll_amount}', (10, 230),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        pyautogui.scroll(-scroll_amount)
        last_action_time = current_time

    # App toggles with hold (1, 2, 3 fingers) - only in gesture mode
    if gesture_mode and count in [1, 2, 3]:
        if last_count_sent != count or current_time - last_action_time > action_cooldown:
            if hold_start is None:
                hold_start = current_time
                hold_count_sent = None
            else:
                elapsed = current_time - hold_start
                if elapsed >= 0.8 and hold_count_sent != count:
                    toggle_app(count)
                    hold_count_sent = count
                    last_count_sent = count
                    last_action_time = current_time
                    hold_start = None

                cv2.putText(img, f'HOLD {count}F ({elapsed:.1f}s)', (10, 260),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
    else:
        if count not in [1, 2, 3]:
            hold_start = None
            hold_count_sent = None

    return img, count, fingers, gesture_mode, scroll_mode


# Window minimize
def minimize_opencv_window(window_name):
    """Minimize the OpenCV window to taskbar"""
    if HAS_WIN32 and platform.system() == "Windows":
        try:
            hwnd = win32gui.FindWindow(None, window_name)
            if hwnd:
                win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
                print("🔽 Window minimized! Press M to restore.")
                return True
            else:
                print("❌ Window not found")
                return False
        except Exception as e:
            print(f"❌ Minimize failed: {e}")
            return False
    else:
        print("⚠️ Minimize only works on Windows with pywin32")
        return False


def restore_opencv_window(window_name):
    """Restore minimized window"""
    if HAS_WIN32 and platform.system() == "Windows":
        try:
            hwnd = win32gui.FindWindow(None, window_name)
            if hwnd:
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                win32gui.SetForegroundWindow(hwnd)
                print("🔼 Window restored!")
                return True
        except Exception as e:
            print(f"❌ Restore failed: {e}")
            return False
    return False


# ========== VIRTUAL PAINTER LOOP ==========
def run_painter_loop():
    global recognized_text, canvas_history, drawing_enabled, drawing_toggle_ready
    global listening, listening_toggle_ready, stt_thread, current_language_name
    global current_speech_language, target_language, language_toggle_ready
    global text_box_enabled, text_box_toggle_ready, text_scroll_offset, text_scroll_ready
    global language_dropdown_open, language_dropdown_toggle_ready, selected_language_index
    global language_dropdown_hover_index, language_dropdown_scroll_offset, max_visible_languages
    global mouse_click_ready, language_list
    global translation_enabled, translation_toggle_ready, translation_target_lang

    # Colors
    WHITE = (255, 255, 255)
    BLACK = (0, 0, 0)
    RED = (0, 0, 255)
    BLUE = (255, 0, 0)
    YELLOW = (0, 255, 255)
    GREEN = (0, 255, 0)
    drawColor = RED
    # Camera setup
    cap = cv2.VideoCapture(0)
    cap.set(3, 1280)
    cap.set(4, 720)
    ret, frame = cap.read()
    height, width = frame.shape[:2] if ret else (720, 1280)

    imgCanvas = np.zeros((height, width, 3), np.uint8)
    pygame.init()
    DISPLAYSURF = pygame.display.set_mode((width, height), flags=pygame.HIDDEN)
    detector = htm.handDetector(detectionCon=0.65, trackCon=0.5)

    xp, yp = 0, 0
    smoothing_factor = 0.7
    prev_x, prev_y = 0, 0
    recognition_mode = "alphabet"
    drawing_coords = []
    is_drawing = False

    # Brush size control
    brushThickness = 25
    MIN_BRUSH_SIZE = 5
    MAX_BRUSH_SIZE = 100
    brush_size_step = 5

    # Minimize state tracking
    is_minimized = False
    minimize_toggle_ready = True

    print("AIR WRITING + CURSOR + GESTURE + VOICE Started!")
    print("P=Drawing Toggle | C=Cursor Mode | G=Gesture Mode | M=Minimize | L=Voice | Q=Quit")
    print("CURSOR: Index=Move, Thumb+Index=Click, Middle+Index=RightClick")
    print("GESTURE: 1F=Notepad, 2F=Chrome, 3F=Explorer, THUMB=CloseTab (gesture mode only)")
    print("A=Alphabet, N=Number, W=Word, SHIFT=Recognize")

    while True:
        success, img = cap.read()
        if not success:
            continue

        img = cv2.flip(img, 1)
        img = detector.findHands(img)
        lmList = detector.findPosition(img, draw=False)

        # Text box toggle with 'B' key
        if keyboard.is_pressed('b') and text_box_toggle_ready:
            text_box_enabled = not text_box_enabled
            text_box_toggle_ready = False
            print(f"📦 TEXT BOX: {'ON' if text_box_enabled else 'OFF'}")
            time.sleep(0.2)
        elif not keyboard.is_pressed('b'):
            text_box_toggle_ready = True

        # Drawing toggle with 'P' key
        if keyboard.is_pressed('p') and drawing_toggle_ready:
            drawing_enabled = not drawing_enabled
            drawing_toggle_ready = False
            print(f"✏️ DRAWING MODE: {'ON' if drawing_enabled else 'OFF'}")
            time.sleep(0.2)
        elif not keyboard.is_pressed('p'):
            drawing_toggle_ready = True

        # Language dropdown toggle with 'J' key
        if keyboard.is_pressed('j'):
            if not language_dropdown_toggle_ready:
                pass
            else:
                language_dropdown_open = not language_dropdown_open
                language_dropdown_toggle_ready = False
                print(f"Language Dropdown: {'OPEN' if language_dropdown_open else 'CLOSED'}")
        else:
            language_dropdown_toggle_ready = True

        # Language selection when dropdown is open
        if language_dropdown_open:
            # Navigate dropdown with arrow keys
            if keyboard.is_pressed('up'):
                language_dropdown_hover_index = max(0, language_dropdown_hover_index - 1)
                time.sleep(0.15)
            elif keyboard.is_pressed('down'):
                language_dropdown_hover_index = min(len(language_list) - 1, language_dropdown_hover_index + 1)
                time.sleep(0.15)
            elif keyboard.is_pressed('enter'):
                selected_language_index = language_dropdown_hover_index
                current_language_name = language_list[selected_language_index]
                current_speech_language = supported_languages.get(current_language_name, "en-IN")
                target_language = translation_codes.get(current_language_name, "en")
                language_dropdown_open = False
                print(f"Selected: {current_language_name}")
                time.sleep(0.3)
            elif keyboard.is_pressed('escape'):
                language_dropdown_open = False
                time.sleep(0.2)

        # Translation toggle with 'T' key
        if keyboard.is_pressed('t') and translation_toggle_ready:
            translation_toggle_ready = False
            if recognized_text.strip():  # Only translate if there's text
                print(f"\n=== TRANSLATION STARTED ===")
                print(f"Original text: {recognized_text[:100]}")
                print(f"Target language: {current_language_name}")

                # Show translating message on screen
                cv2.putText(img, f'TRANSLATING TO {current_language_name.upper()}...', (width // 2 - 200, height // 2),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 255), 3)
                cv2.imshow("AIR WRITER PRO - Cursor + Gestures + Recognition", img)
                cv2.waitKey(1)

                try:
                    translated = translate_with_gemini(recognized_text, current_language_name)
                    if translated and translated != recognized_text:
                        recognized_text = translated
                        print(f"Translated text: {translated[:100]}")
                        print(f"=== TRANSLATION COMPLETE ===")
                        print(f"\nPress B to view translated text in text box\n")
                    else:
                        print("Translation returned same text or empty")
                except Exception as e:
                    print(f"Translation failed: {e}")
            else:
                print("\n⚠️ No text to translate! Speak or write something first.\n")
            time.sleep(0.5)
        elif not keyboard.is_pressed('t'):
            translation_toggle_ready = True
        if keyboard.is_pressed('l') and listening_toggle_ready:
            listening = not listening
            listening_toggle_ready = False

            if listening:
                print(f"🎙️ SPEECH-TO-TEXT: ON (listening in {current_language_name}...)")
                stt_thread = threading.Thread(target=speech_to_text_loop, daemon=True)
                stt_thread.start()
            else:
                print("🔇 SPEECH-TO-TEXT: OFF (will stop after current phrase)")
            time.sleep(0.3)
        elif not keyboard.is_pressed('l'):
            listening_toggle_ready = True

        # Process gestures and cursor
        img, finger_count, fingers, gesture_mode, scroll_mode = process_gestures(img, lmList, detector)
        img = process_cursor_control(img, lmList, detector, fingers)

        # Left panel UI
        cv2.rectangle(img, (10, 10), (430, 360), (40, 40, 40), -1)
        cv2.putText(img, 'AIR WRITER PRO', (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
        cv2.putText(img, f'Mode: {recognition_mode.upper()}', (20, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.6, GREEN, 2)
        cv2.putText(img, f'Fingers: {finger_count} {fingers}', (20, 105), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                    (255, 255, 255), 1)

        # Status indicators
        gesture_color = (0, 255, 0) if gesture_mode else (100, 100, 100)
        cursor_color = (255, 0, 255) if cursor_mode else (100, 100, 100)
        drawing_color = (0, 255, 255) if drawing_enabled else (100, 100, 100)
        stt_color = (0, 255, 0) if listening else (100, 100, 100)

        cv2.putText(img, f'Gestures: {"ON" if gesture_mode else "OFF"}', (20, 135),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, gesture_color, 2)
        cv2.putText(img, f'Cursor: {"ON" if cursor_mode else "OFF"}', (20, 165),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, cursor_color, 2)
        cv2.putText(img, f'Drawing: {"ON" if drawing_enabled else "OFF"}', (20, 195),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, drawing_color, 2)
        cv2.putText(img, f'Voice: {"ON" if listening else "OFF"} ({current_language_name})', (20, 225),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, stt_color, 2)

        cv2.putText(img, f'Scroll: {scroll_mode.upper()}', (20, 255),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)
        cv2.putText(img, f'Undo: {len(canvas_history)}', (20, 285),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        cv2.putText(img, f'Brush: {brushThickness}px', (20, 315),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 165, 0), 2)
        cv2.putText(img, 'Index UP=Draw | DOWN=Move', (20, 375),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

        # Language Dropdown Menu
        if language_dropdown_open:
            dropdown_x = 450
            dropdown_y = 50
            dropdown_width = 200
            dropdown_height = 40 + (len(language_list) * 35) + 20

            # Dropdown background
            cv2.rectangle(img, (dropdown_x, dropdown_y), (dropdown_x + dropdown_width, dropdown_y + dropdown_height),
                          (50, 50, 50), -1)
            cv2.rectangle(img, (dropdown_x, dropdown_y), (dropdown_x + dropdown_width, dropdown_y + dropdown_height),
                          (0, 255, 255), 3)

            # Dropdown title
            cv2.putText(img, 'SELECT LANGUAGE', (dropdown_x + 20, dropdown_y + 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

            # Language options
            for i, lang in enumerate(language_list):
                option_y = dropdown_y + 60 + (i * 35)

                # Highlight selected and hovered items
                if i == selected_language_index:
                    cv2.rectangle(img, (dropdown_x + 10, option_y - 25),
                                  (dropdown_x + dropdown_width - 10, option_y + 5), (0, 150, 0), -1)
                elif i == language_dropdown_hover_index:
                    cv2.rectangle(img, (dropdown_x + 10, option_y - 25),
                                  (dropdown_x + dropdown_width - 10, option_y + 5), (100, 100, 0), -1)

                # Text color
                if i == selected_language_index:
                    color = (0, 255, 0)
                elif i == language_dropdown_hover_index:
                    color = (0, 255, 255)
                else:
                    color = (255, 255, 255)

                cv2.putText(img, lang, (dropdown_x + 20, option_y),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

            # Instructions
            instruction_y = dropdown_y + dropdown_height - 15
            cv2.putText(img, 'UP/DOWN | ENTER | ESC', (dropdown_x + 20, instruction_y),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

        # Text Box - Only show when enabled
        if text_box_enabled:
            # Split text into lines
            max_chars_per_line = 45
            lines = []
            words = recognized_text.split(' ')
            current_line = ""

            for word in words:
                if len(current_line + word + " ") <= max_chars_per_line:
                    current_line += word + " "
                else:
                    if current_line:
                        lines.append(current_line.strip())
                    current_line = word + " "
            if current_line:
                lines.append(current_line.strip())

            # Calculate visible lines
            max_visible_lines = 4
            total_lines = len(lines)
            start_line = max(0, min(text_scroll_offset, total_lines - max_visible_lines))
            end_line = min(start_line + max_visible_lines, total_lines)
            visible_lines = lines[start_line:end_line]

            # Text box coordinates
            x1 = 10
            x2 = x1 + 450
            y1 = 370
            y2 = y1 + 140

            # Draw background and border
            cv2.rectangle(img, (x1, y1), (x2, y2), (40, 40, 40), -1)
            cv2.rectangle(img, (x1, y1), (x2, y2), GREEN, 2)

            # Draw title
            cv2.putText(img, 'RECOGNIZED TEXT:', (x1 + 10, y1 + 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

            # Draw visible lines
            for i, line in enumerate(visible_lines):
                y_pos = y1 + 55 + (i * 22)
                # Truncate line if too long
                if len(line) > max_chars_per_line:
                    line = line[:max_chars_per_line - 3] + "..."

                # Use PIL for Unicode text rendering
                if any(ord(char) > 127 for char in line):
                    pil_img = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
                    draw = ImageDraw.Draw(pil_img)

                    # Select font based on language
                    font = None
                    if current_language_name == "Hindi":
                        font_paths = [
                            "C:/Windows/Fonts/NirmalaUI.ttf",
                            "C:/Windows/Fonts/mangal.ttf",
                            "C:/Windows/Fonts/Nirmala.ttf",
                            "C:/Windows/Fonts/kokila.ttf"
                        ]
                    elif current_language_name == "Telugu":
                        font_paths = [
                            "C:/Windows/Fonts/NirmalaUI.ttf",
                            "C:/Windows/Fonts/gautami.ttf",
                            "C:/Windows/Fonts/Nirmala.ttf"
                        ]
                    else:
                        font_paths = ["C:/Windows/Fonts/arial.ttf"]

                    for font_path in font_paths:
                        try:
                            if os.path.exists(font_path):
                                font = ImageFont.truetype(font_path, 16)
                                break
                        except Exception as e:
                            continue

                    if font is None:
                        try:
                            font = ImageFont.truetype("arial.ttf", 16)
                        except:
                            font = ImageFont.load_default()

                    draw.text((x1 + 10, y_pos - 18), line, font=font, fill=(255, 255, 255))
                    img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
                else:
                    cv2.putText(img, line, (x1 + 10, y_pos),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

            # Scroll info
            scroll_info = f'Lines: {start_line + 1}-{end_line}/{total_lines}'
            cv2.putText(img, scroll_info, (x1 + 10, y2 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)

            # Draw scroll bar
            if total_lines > max_visible_lines:
                scroll_bar_x = x2 - 15
                scroll_bar_y1 = y1 + 35
                scroll_bar_y2 = y2 - 20
                scroll_bar_height = scroll_bar_y2 - scroll_bar_y1

                # Scroll track
                cv2.rectangle(img, (scroll_bar_x, scroll_bar_y1), (scroll_bar_x + 10, scroll_bar_y2), (80, 80, 80), -1)
                cv2.rectangle(img, (scroll_bar_x, scroll_bar_y1), (scroll_bar_x + 10, scroll_bar_y2), (150, 150, 150),
                              1)

                # Scroll thumb
                thumb_height = max(20, int(scroll_bar_height * max_visible_lines / total_lines))
                thumb_pos = int(scroll_bar_y1 + (scroll_bar_height - thumb_height) * start_line / max(1,
                                                                                                      total_lines - max_visible_lines))
                cv2.rectangle(img, (scroll_bar_x + 1, thumb_pos), (scroll_bar_x + 9, thumb_pos + thumb_height),
                              (200, 200, 200), -1)
                cv2.rectangle(img, (scroll_bar_x + 1, thumb_pos), (scroll_bar_x + 9, thumb_pos + thumb_height),
                              (255, 255, 255), 2)

        # Instructions - Bottom
        cv2.rectangle(img, (10, height - 100), (width - 10, height - 10), (40, 40, 40), -1)
        cv2.putText(img,
                    "P=Drawing | B=TextBox | J=Language | T=Translate | M=Minimize | C=Cursor | G=Gestures | L=Voice | A=Alphabet | N=Number | W=Word | SHIFT=Recognize | CTRL=Undo | 5=Clear",
                    (20, height - 75), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        cv2.putText(img,
                    "CURSOR: Thumb+Index=Click | Middle+Index=RightClick | GESTURE: THUMB=CloseTab | 1F=Notepad | 2F=Chrome | 3F=Explorer",
                    (20, height - 50), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        cv2.putText(img,
                    "4F=ScrollUp | 5F=ScrollDown | +/-=BrushSize | 1/2/3=ScrollSpeed | SPACE=Space | BACKSPACE=Delete | Q=Quit | DROPDOWN: UP/DOWN/ENTER/ESC",
                    (20, height - 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 200, 0), 1)

        # Text box scroll controls (keyboard and mouse)
        if text_box_enabled:
            # Mouse wheel scrolling
            mouse_x, mouse_y = pyautogui.position()
            # Convert screen coordinates to image coordinates
            if text_box_enabled and x1 <= mouse_x <= x2 and y1 <= mouse_y <= y2:
                # Mouse is over text box - enable wheel scrolling
                pass  # Mouse wheel events are handled by OpenCV automatically

            # Keyboard scrolling
            if keyboard.is_pressed('up') and text_scroll_ready:
                text_scroll_offset = max(0, text_scroll_offset - 1)
                text_scroll_ready = False
                time.sleep(0.2)
            elif keyboard.is_pressed('down') and text_scroll_ready:
                # Calculate max lines for scrolling
                chars_per_line = 50
                lines = []
                words = recognized_text.split(' ')
                current_line = ""
                for word in words:
                    if len(current_line + word + " ") <= chars_per_line:
                        current_line += word + " "
                    else:
                        if current_line:
                            lines.append(current_line.strip())
                        current_line = word + " "
                if current_line:
                    lines.append(current_line.strip())

                max_scroll = max(0, len(lines) - 4)
                text_scroll_offset = min(text_scroll_offset + 1, max_scroll)
                text_scroll_ready = False
                time.sleep(0.2)
            elif not keyboard.is_pressed('up') and not keyboard.is_pressed('down'):
                text_scroll_ready = True

        # Drawing logic
        current_x, current_y = 0, 0
        should_draw = False

        if drawing_enabled and len(lmList) > 0 and not cursor_mode and not (
                gesture_mode and finger_count in [1, 2, 3, 4, 5]):
            x1, y1 = lmList[8][1], lmList[8][2]
            if prev_x == 0 and prev_y == 0:
                prev_x, prev_y = x1, y1
            current_x = int(prev_x * smoothing_factor + x1 * (1 - smoothing_factor))
            current_y = int(prev_y * smoothing_factor + y1 * (1 - smoothing_factor))
            prev_x, prev_y = current_x, current_y

            if fingers[1] == 1:
                should_draw = True
                cv2.circle(img, (current_x, current_y), 20, (0, 0, 255), 2)
                cv2.circle(img, (current_x, current_y), 8, (0, 0, 255), cv2.FILLED)
            else:
                cv2.circle(img, (current_x, current_y), 15, (0, 255, 0), 2)
                cv2.circle(img, (current_x, current_y), 5, (0, 255, 0), cv2.FILLED)
        else:
            prev_x, prev_y = 0, 0

        # Drawing execution
        if should_draw and drawing_enabled:
            drawing_coords.append((current_x, current_y))
            if not is_drawing:
                is_drawing = True
                if drawing_coords:
                    canvas_history.append(imgCanvas.copy())
                    if len(canvas_history) > 15:
                        canvas_history.pop(0)
            if xp == 0 and yp == 0:
                xp, yp = current_x, current_y
            movement = np.sqrt((current_x - xp) ** 2 + (current_y - yp) ** 2)
            if movement > 2:
                cv2.line(img, (xp, yp), (current_x, current_y), drawColor, brushThickness)
                cv2.line(imgCanvas, (xp, yp), (current_x, current_y), drawColor, brushThickness)
                pygame.draw.line(DISPLAYSURF, WHITE, (xp, yp), (current_x, current_y), brushThickness)
            xp, yp = current_x, current_y
        else:
            if is_drawing:
                is_drawing = False
            xp, yp = 0, 0

        # Keyboard controls
        key_actions = {
            'a': lambda: ("alphabet", "✅ Mode: ALPHABET"),
            'n': lambda: ("number", "✅ Mode: NUMBER"),
            'w': lambda: ("word", "✅ Mode: WORD"),
            'r': lambda: (RED, "🔴 Red color"),
            'y': lambda: (YELLOW, "🟡 Yellow color"),
            'b': lambda: (BLUE, "🔵 Blue color")
        }

        for key, action in key_actions.items():
            if keyboard.is_pressed(key) and key not in ['g', 'c', 'm', 'p', 'l']:
                result = action()
                if key in ['a', 'n', 'w']:
                    recognition_mode = result[0]
                elif key in ['r', 'y', 'b']:
                    drawColor = result[0]
                print(result[1])
                time.sleep(0.2)
                break

        # Brush size controls
        if keyboard.is_pressed('=') or keyboard.is_pressed('+'):
            brushThickness = min(brushThickness + brush_size_step, MAX_BRUSH_SIZE)
            print(f"🖌️ Brush size: {brushThickness}px")
            time.sleep(0.2)

        if keyboard.is_pressed('-'):
            brushThickness = max(brushThickness - brush_size_step, MIN_BRUSH_SIZE)
            print(f"🖌️ Brush size: {brushThickness}px")
            time.sleep(0.2)

        # Minimize/Restore with 'M' key
        if keyboard.is_pressed('m') and minimize_toggle_ready:
            minimize_toggle_ready = False
            if not is_minimized:
                if minimize_opencv_window("AIR WRITER PRO - Cursor + Gestures + Recognition"):
                    is_minimized = True
            else:
                if restore_opencv_window("AIR WRITER PRO - Cursor + Gestures + Recognition"):
                    is_minimized = False
            time.sleep(0.3)
        elif not keyboard.is_pressed('m'):
            minimize_toggle_ready = True

        # Undo
        if keyboard.is_pressed('ctrl'):
            if canvas_history:
                imgCanvas = canvas_history.pop().copy()
                pygame.draw.rect(DISPLAYSURF, BLACK, (0, 0, width, height))
                gray = cv2.cvtColor(imgCanvas, cv2.COLOR_BGR2GRAY)
                contours, _ = cv2.findContours(gray, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                for contour in contours:
                    for point in contour:
                        x, y = point[0]
                        pygame.draw.circle(DISPLAYSURF, WHITE, (x, y), 2)
                print("↩️ Undo")
            time.sleep(0.3)

        # Clear canvas
        if keyboard.is_pressed('5'):
            if drawing_coords:
                canvas_history.append(imgCanvas.copy())
            imgCanvas = np.zeros((height, width, 3), np.uint8)
            pygame.draw.rect(DISPLAYSURF, BLACK, (0, 0, width, height))
            drawing_coords = []
            xp, yp = 0, 0
            is_drawing = False
            print("🗑️ Canvas cleared")
            time.sleep(0.3)

        # Recognition (Gemini)
        if keyboard.is_pressed('shift'):
            if len(drawing_coords) > 8:
                print(f"🤖 Recognizing ({recognition_mode})...")
                x_coords = [p[0] for p in drawing_coords]
                y_coords = [p[1] for p in drawing_coords]
                rect_min_x = max(min(x_coords) - 15, 0)
                rect_max_x = min(max(x_coords) + 15, width)
                rect_min_y = max(min(y_coords) - 15, 0)
                rect_max_y = min(max(y_coords) + 15, height)
                drawn_char = imgCanvas[rect_min_y:rect_max_y, rect_min_x:rect_max_x]

                if drawn_char.size > 0:
                    result = recognize_with_gemini(drawn_char, recognition_mode)
                    if result != "?":
                        recognized_text += result
                        print(f"✅ Recognized: '{result}'")
                        try:
                            pyautogui.write(result, interval=0.05)
                        except Exception as e:
                            print(f"❌ Error typing: {e}")
                    else:
                        print("❌ Unclear - try again")

                canvas_history.append(imgCanvas.copy())
                imgCanvas = np.zeros((height, width, 3), np.uint8)
                pygame.draw.rect(DISPLAYSURF, BLACK, (0, 0, width, height))
                drawing_coords = []
                xp, yp = 0, 0
                is_drawing = False
            else:
                print("⚠️ Draw something first!")
            time.sleep(0.5)

        # Space and Backspace
        if keyboard.is_pressed('space'):
            recognized_text += " "
            pyautogui.press('space')
            print("⌨️ Space added")
            time.sleep(0.3)

        if keyboard.is_pressed('backspace'):
            if recognized_text:
                recognized_text = recognized_text[:-1]
                pyautogui.press('backspace')
                print("⌨️ Deleted character")
            time.sleep(0.3)

        # Canvas overlay
        imgGray = cv2.cvtColor(imgCanvas, cv2.COLOR_BGR2GRAY)
        _, imgInv = cv2.threshold(imgGray, 50, 255, cv2.THRESH_BINARY_INV)
        imgInv = cv2.cvtColor(imgInv, cv2.COLOR_GRAY2BGR)
        img = cv2.bitwise_and(img, imgInv)
        img = cv2.bitwise_or(img, imgCanvas)

        pygame.display.update()
        yield img, lmList, cap, detector


# ========== RUN APP ==========
def main():
    global listening, language_dropdown_open, mouse_click_ready, language_list, max_visible_languages
    global selected_language_index, current_language_name, supported_languages, translation_codes
    global current_speech_language, target_language, language_dropdown_scroll_offset, text_box_enabled, text_scroll_offset

    screen_info = pyautogui.size()
    DISPLAY_WIDTH = screen_info.width
    DISPLAY_HEIGHT = screen_info.height

    print(f"Screen Resolution: {DISPLAY_WIDTH}x{DISPLAY_HEIGHT}")

    # Create fullscreen window
    window_name = "AIR WRITER PRO - Cursor + Gestures + Recognition"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.setWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    painter = run_painter_loop()

    try:
        for img, lmList, cap, detector in painter:
            if img is not None and len(img.shape) == 3 and img.shape[2] == 3:
                cv2.imshow(window_name, img)
            else:
                print("⚠️ Invalid image for display")
                continue

            # Handle mouse wheel events for text box scrolling
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("👋 Quitting...")
                listening = False  # Stop STT loop
                cap.release()
                cv2.destroyAllWindows()
                pygame.quit()
                break

            # Mouse click handling for language dropdown
            if language_dropdown_open and mouse_click_ready:
                try:
                    mouse_pos = pyautogui.position()
                    dropdown_x = 450
                    dropdown_y = 50
                    dropdown_width = 200

                    # Check if mouse clicked in dropdown area
                    if (dropdown_x <= mouse_pos.x <= dropdown_x + dropdown_width and
                            dropdown_y + 45 <= mouse_pos.y <= dropdown_y + 45 + (
                                    min(len(language_list), max_visible_languages) * 30)):

                        # Calculate which language was clicked
                        relative_y = mouse_pos.y - (dropdown_y + 45)
                        clicked_index = int(relative_y // 30) + language_dropdown_scroll_offset

                        if 0 <= clicked_index < len(language_list):
                            # Select the clicked language
                            selected_language_index = clicked_index
                            current_language_name = language_list[selected_language_index]
                            current_speech_language = supported_languages.get(current_language_name, "en-IN")
                            target_language = translation_codes.get(current_language_name, "en")
                            language_dropdown_open = False
                            print(f"Selected: {current_language_name} - Now speak in {current_language_name}")
                            mouse_click_ready = False
                            time.sleep(0.3)
                except:
                    pass

            # Reset mouse click ready state
            if not language_dropdown_open:
                mouse_click_ready = True

            # Mouse wheel scrolling for text box
            if text_box_enabled:
                # Get mouse position
                try:
                    mouse_pos = pyautogui.position()
                    # Check if mouse is over text box area (approximate screen coordinates)
                    # This is a simplified check - you can scroll anywhere when text box is enabled
                    if keyboard.is_pressed('ctrl'):  # Ctrl + scroll for text box
                        if keyboard.is_pressed('up'):
                            text_scroll_offset = max(0, text_scroll_offset - 1)
                            time.sleep(0.1)
                        elif keyboard.is_pressed('down'):
                            # Calculate max scroll
                            chars_per_line = 50
                            lines = []
                            words = recognized_text.split(' ')
                            current_line = ""
                            for word in words:
                                if len(current_line + word + " ") <= chars_per_line:
                                    current_line += word + " "
                                else:
                                    if current_line:
                                        lines.append(current_line.strip())
                                    current_line = word + " "
                            if current_line:
                                lines.append(current_line.strip())
                            max_scroll = max(0, len(lines) - 4)
                            text_scroll_offset = min(text_scroll_offset + 1, max_scroll)
                            time.sleep(0.1)
                except:
                    pass
    except KeyboardInterrupt:
        print("\n👋 Interrupted by user")
    finally:
        try:
            listening = False
            cv2.destroyAllWindows()
            pygame.quit()
        except:
            pass


if __name__ == "__main__":
    main()








# import cv2
# import numpy as np
# import HandTrackingModule as htm
# import keyboard
# import pygame
# import time
# import google.generativeai as genai
# from PIL import Image, ImageDraw, ImageFont
# import pyautogui
# import platform
# import subprocess
# import os
# import threading
# import speech_recognition as sr
# from googletrans import Translator
# import pyperclip
#
# # For window minimize functionality
# try:
#     import win32gui
#     import win32con
#     HAS_WIN32 = True
# except ImportError:
#     HAS_WIN32 = False
#     print("⚠️ win32gui not installed. Install with: pip install pywin32")
#
# # ==================== GLOBAL STATE ====================
# recognized_text = ""
# canvas_history = []
#
# # Gesture control state
# hold_start = None
# hold_count_sent = None
# last_count_sent = None
# gesture_mode = False
# gesture_toggle_ready = True
# scroll_mode = 'medium'
# last_action_time = 0
# action_cooldown = 1.5
#
# # Cursor control state
# cursor_mode = False
# cursor_toggle_ready = True
# prev_cursor_x, prev_cursor_y = 0, 0
# click_ready = True
# right_click_ready = True
#
# # Drawing toggle state
# drawing_enabled = True  # Start with drawing ON by default
# drawing_toggle_ready = True
#
# # Text box display toggle state
# text_box_enabled = False  # Start with text box OFF by default
# text_box_toggle_ready = True
#
# # Application state
# app_states = {
#     'notepad': None,
#     'explorer': None
# }
#
# # Window handle for minimize
# opencv_window_handle = None
#
# # ==================== GEMINI CONFIG ====================
# GEMINI_API_KEY = "AIzaSyDqX1f-rpLOBRLbWKlw-s3VQ7sPEenlKCw"
# genai.configure(api_key=GEMINI_API_KEY)
# model_gemini = genai.GenerativeModel('models/gemini-2.5-flash')
# last_request_time = 0
# MIN_REQUEST_INTERVAL = 4
#
# # ==================== SPEECH TO TEXT CONFIG ====================
# listening = False
# listening_toggle_ready = True
# stt_thread = None
# r = sr.Recognizer()
# mic = sr.Microphone()
# translator = Translator()
#
# # Multi-language support
# current_speech_language = "en-IN"  # Default to English (India)
# target_language = "en"             # Default target language
# language_toggle_ready = True
#
# # Supported languages for speech recognition
# supported_languages = {
#     "English": "en-IN",
#     "Telugu": "te-IN",
#     "Hindi": "hi-IN",
#     "Tamil": "ta-IN",
#     "Kannada": "kn-IN",
#     "Malayalam": "ml-IN",
#     "Bengali": "bn-IN",
#     "Gujarati": "gu-IN",
#     "Marathi": "mr-IN",
#     "Punjabi": "pa-IN",
#     "Urdu": "ur-IN"
# }
#
# # Language codes for translation
# translation_codes = {
#     "English": "en",
#     "Telugu": "te",
#     "Hindi": "hi",
#     "Tamil": "ta",
#     "Kannada": "kn",
#     "Malayalam": "ml",
#     "Bengali": "bn",
#     "Gujarati": "gu",
#     "Marathi": "mr",
#     "Punjabi": "pa",
#     "Urdu": "ur"
# }
#
# current_language_name = "English"  # Default language name
#
#
# def translate_text(text, target_lang="en"):
#     """Translate text to target language"""
#     try:
#         if target_lang == "en" and current_speech_language.startswith("en"):
#             return text  # No translation needed
#
#         translation = translator.translate(text, dest=target_lang)
#         return translation.text
#     except Exception as e:
#         print(f"❌ Translation error: {e}")
#         return text
#
# def speech_to_text_loop():
#     """
#     Enhanced multi-language speech-to-text loop.
#     Supports multiple Indian languages with translation.
#     """
#     global listening, recognized_text, current_speech_language, target_language, current_language_name
#     try:
#         with mic as source:
#             print(f"🎙️ Calibrating microphone for {current_language_name}...")
#             r.adjust_for_ambient_noise(source, duration=0.7)
#             print(f"🎙️ Ready! Speaking in {current_language_name} ({current_speech_language})")
#     except Exception as e:
#         print(f"❌ Microphone error: {e}")
#         listening = False
#         return
#
#     while listening:
#         try:
#             with mic as source:
#                 print(f"🎙️ Listening in {current_language_name}...")
#                 audio = r.listen(source, phrase_time_limit=8)
#
#             # Recognize speech in the selected language
#             text = r.recognize_google(audio, language=current_speech_language)
#             if text:
#                 text = text.strip()
#                 print(f"🎤 Recognized ({current_language_name}): {text}")
#
#                 # Translate if needed (for non-English languages)
#                 if current_language_name != "English":
#                     # For Hindi, keep original text in Devanagari script
#                     if current_language_name == "Hindi":
#                         final_text = text  # Keep Hindi text as-is
#                     else:
#                         # For other languages, translate to native script
#                         translated = translate_text(text, target_language)
#                         print(f"🌐 Translated to {target_language}: {translated}")
#                         final_text = translated
#                 else:
#                     final_text = text
#
#                 # Append to on-screen recognized_text
#                 recognized_text += " " + final_text
#
#                 # Type into currently focused window
#                 try:
#                     # Use clipboard for Unicode text
#                     pyperclip.copy(final_text)
#                     time.sleep(0.1)
#                     pyautogui.hotkey('ctrl', 'v')
#                     print(f"✅ Pasted: {final_text}")
#                 except Exception as e:
#                     print(f"❌ Paste error: {e}")
#                     print("Make sure WordPad/text editor is focused")
#
#         except sr.UnknownValueError:
#             print("🤔 Could not understand audio")
#         except sr.RequestError as e:
#             print(f"❌ STT API error: {e}")
#             time.sleep(1)
#         except Exception as e:
#             print(f"❌ STT error: {e}")
#             time.sleep(0.5)
#
#
# # ========== HANDWRITING RECOGNITION ==========
# def recognize_with_gemini(image_array, recognition_mode="alphabet"):
#     global last_request_time
#     try:
#         time_since_last = time.time() - last_request_time
#         if time_since_last < MIN_REQUEST_INTERVAL:
#             time.sleep(MIN_REQUEST_INTERVAL - time_since_last)
#
#         pil_img = Image.fromarray(cv2.cvtColor(image_array, cv2.COLOR_BGR2RGB))
#
#         if recognition_mode == "alphabet":
#             prompt = "Look at this handwritten character. Reply with ONLY one letter (a-z). Just the single letter, nothing else."
#         elif recognition_mode == "number":
#             prompt = "Look at this handwritten number. Reply with ONLY the full number (can be multiple digits). Just the number, nothing else."
#         elif recognition_mode == "word":
#             prompt = "Look at this handwritten word. Reply with ONLY the complete word you see. Just the word, nothing else."
#         else:
#             prompt = "Look at this handwritten text. Reply with what you see."
#
#         response = model_gemini.generate_content([prompt, pil_img])
#         last_request_time = time.time()
#         result = response.text.strip().lower()
#         return result if result else "?"
#     except Exception as e:
#         print(f"❌ Gemini Error: {str(e)}")
#         return "?"
#
#
# # ========== APP MANAGEMENT ==========
# def close_app(app_name):
#     try:
#         if app_name == 'notepad':
#             if app_states['notepad'] and app_states['notepad'].poll() is None:
#                 app_states['notepad'].terminate()
#                 app_states['notepad'] = None
#                 print("❌ Notepad closed!")
#         elif app_name == 'explorer':
#             pyautogui.hotkey('alt', 'f4')
#             time.sleep(0.3)
#             app_states['explorer'] = None
#             print("❌ Explorer closed!")
#     except Exception as e:
#         print(f"Close failed for {app_name}: {e}")
#
#
# def toggle_app(count):
#     """
#     1 finger: toggle WordPad
#     2 fingers: Open Chrome
#     3 fingers: toggle Explorer
#     """
#     if count == 1:
#         if app_states['notepad'] is None or app_states['notepad'].poll() is not None:
#             # Use WordPad instead of Notepad for better Unicode support
#             try:
#                 app_states['notepad'] = subprocess.Popen(["write.exe"])  # WordPad
#                 print("🗒️ WordPad opened (better Unicode support)!")
#             except:
#                 app_states['notepad'] = subprocess.Popen(["notepad.exe"])
#                 print("🖊️ Notepad opened!")
#         else:
#             close_app('notepad')
#
#     elif count == 2:
#         try:
#             if platform.system() == "Windows":
#                 chrome_paths = [
#                     "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
#                     "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
#                     os.path.expanduser("~\\AppData\\Local\\Google\\Chrome\\Application\\chrome.exe")
#                 ]
#                 chrome_opened = False
#                 for path in chrome_paths:
#                     if os.path.exists(path):
#                         subprocess.Popen([path])
#                         print("🌐 Chrome opened!")
#                         chrome_opened = True
#                         break
#                 if not chrome_opened:
#                     print("❌ Chrome not found.")
#             elif platform.system() == "Darwin":
#                 subprocess.Popen(["open", "-a", "Google Chrome"])
#                 print("🌐 Chrome opened!")
#             else:
#                 subprocess.Popen(["google-chrome"])
#                 print("🌐 Chrome opened!")
#         except Exception as e:
#             print(f"❌ Chrome open failed: {e}")
#
#     elif count == 3:
#         if app_states['explorer'] is None:
#             if platform.system() == "Windows":
#                 app_states['explorer'] = subprocess.Popen(["explorer.exe", "."])
#             else:
#                 app_states['explorer'] = subprocess.Popen(["xdg-open", "."])
#             time.sleep(0.5)
#             print("📁 Explorer opened!")
#         else:
#             close_app('explorer')
#
#
# def close_with_thumb(fingers, lmList):
#     """Close active TAB when only thumb is up - ONLY IN GESTURE MODE"""
#     if fingers == [1, 0, 0, 0, 0] and len(lmList) > 0:
#         pyautogui.hotkey('ctrl', 'w')
#         print("👍❌ THUMB CLOSE - Tab closed!")
#         time.sleep(0.8)
#         return True
#     return False
#
#
# def process_cursor_control(img, lmList, detector, fingers):
#     global cursor_mode, cursor_toggle_ready, prev_cursor_x, prev_cursor_y
#     global click_ready, right_click_ready
#
#     # Toggle cursor mode with 'C' key
#     if keyboard.is_pressed('c') and cursor_toggle_ready:
#         cursor_mode = not cursor_mode
#         cursor_toggle_ready = False
#         print(f"🖱️ CURSOR MODE: {'ON' if cursor_mode else 'OFF'}")
#         if cursor_mode:
#             print("   (Gesture mode auto-disabled)")
#         time.sleep(0.2)
#     elif not keyboard.is_pressed('c'):
#         cursor_toggle_ready = True
#
#     if not cursor_mode or len(lmList) == 0:
#         return img
#
#     # Get screen dimensions
#     screen_width, screen_height = pyautogui.size()
#     cam_height, cam_width = img.shape[:2]
#
#     # Use index finger tip (landmark 8) for cursor
#     index_x, index_y = lmList[8][1], lmList[8][2]
#
#     # Maximum speed
#     pyautogui.FAILSAFE = False
#     pyautogui.PAUSE = 0
#     pyautogui.MINIMUM_DURATION = 0
#     pyautogui.MINIMUM_SLEEP = 0
#
#     # Define tracking area
#     margin = 80
#
#     # Correct mapping - hand left = cursor left, hand right = cursor right
#     screen_x = np.interp(index_x, [margin, cam_width - margin], [0, screen_width])
#     screen_y = np.interp(index_y, [margin, cam_height - margin], [0, screen_height])
#
#     screen_x = int(screen_x)
#     screen_y = int(screen_y)
#
#     # Clamp to screen bounds
#     screen_x = max(0, min(screen_width - 1, screen_x))
#     screen_y = max(0, min(screen_height - 1, screen_y))
#
#     pyautogui.moveTo(screen_x, screen_y, duration=0, _pause=False)
#
#     # Click detection
#     if len(lmList) >= 9:
#         thumb_x, thumb_y = lmList[4][1], lmList[4][2]
#         distance_thumb_index = np.sqrt((thumb_x - index_x)**2 + (thumb_y - index_y)**2)
#
#         # Left Click
#         if distance_thumb_index < 35 and click_ready:
#             pyautogui.click(duration=0, _pause=False)
#             cv2.putText(img, "CLICK!", (index_x + 20, index_y - 20),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
#             click_ready = False
#             print("🖱️ Click!")
#         elif distance_thumb_index > 50:
#             click_ready = True
#
#         # Right Click
#         if len(lmList) >= 13:
#             middle_x, middle_y = lmList[12][1], lmList[12][2]
#             distance_middle_index = np.sqrt((middle_x - index_x)**2 + (middle_y - index_y)**2)
#
#             if distance_middle_index < 35 and right_click_ready and distance_thumb_index > 50:
#                 pyautogui.rightClick(duration=0, _pause=False)
#                 cv2.putText(img, "RIGHT!", (index_x + 20, index_y + 30),
#                             cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2)
#                 right_click_ready = False
#                 print("🖱️ Right Click!")
#             elif distance_middle_index > 50:
#                 right_click_ready = True
#
#     # Visual feedback
#     cv2.circle(img, (index_x, index_y), 12, (255, 0, 255), cv2.FILLED)
#     cv2.circle(img, (index_x, index_y), 18, (255, 255, 0), 2)
#     cv2.putText(img, f"({screen_x},{screen_y})", (index_x + 25, index_y - 10),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
#
#     return img
#
#
# # ========== GESTURE PROCESSING ==========
# def process_gestures(img, lmList, detector):
#     global hold_start, hold_count_sent, last_count_sent, gesture_mode, gesture_toggle_ready
#     global scroll_mode, last_action_time, action_cooldown, cursor_mode
#
#     # Disable PyAutoGUI fail-safe for gestures
#     pyautogui.FAILSAFE = False
#
#     current_time = time.time()
#
#     # Gesture mode toggle (auto-disable if cursor mode is on)
#     if keyboard.is_pressed('g') and gesture_toggle_ready:
#         if not cursor_mode:
#             gesture_mode = not gesture_mode
#             gesture_toggle_ready = False
#             print(f"🎯 GESTURE MODE: {'ON' if gesture_mode else 'OFF'}")
#         else:
#             print("⚠️ Disable cursor mode first (press C)")
#             gesture_toggle_ready = False
#     elif not keyboard.is_pressed('g'):
#         gesture_toggle_ready = True
#
#     # Auto-disable gesture mode if cursor mode is on
#     if cursor_mode and gesture_mode:
#         gesture_mode = False
#
#     # Scroll mode selection
#     if keyboard.is_pressed('1'):
#         scroll_mode = 'slow'
#         print("🐌 SCROLL MODE: SLOW")
#         time.sleep(0.3)
#     if keyboard.is_pressed('2'):
#         scroll_mode = 'medium'
#         print("⚡ SCROLL MODE: MEDIUM")
#         time.sleep(0.3)
#     if keyboard.is_pressed('3'):
#         scroll_mode = 'fast'
#         print("🚀 SCROLL MODE: FAST")
#         time.sleep(0.3)
#
#     # Finger detection
#     if len(lmList) == 0:
#         fingers = [0, 0, 0, 0, 0]
#         count = 0
#         hold_start = None
#         hold_count_sent = None
#     else:
#         fingers = detector.fingersUp()
#         count = sum(1 for f in fingers if f == 1)
#
#         # Thumb close only in gesture mode
#         if gesture_mode and fingers == [1, 0, 0, 0, 0]:
#             if current_time - last_action_time > 1.0:
#                 if close_with_thumb(fingers, lmList):
#                     last_action_time = current_time
#
#     # Scrolling (4 or 5 fingers)
#     scroll_amounts = {'slow': 10, 'medium': 35, 'fast': 100}
#     scroll_amount = scroll_amounts[scroll_mode]
#
#     if count == 4 and current_time - last_action_time > 0.2:
#         cv2.putText(img, f'↑ SCROLL {scroll_mode.upper()} x{scroll_amount}', (10, 230),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
#         pyautogui.scroll(scroll_amount)
#         last_action_time = current_time
#     elif count == 5 and current_time - last_action_time > 0.2:
#         cv2.putText(img, f'↓ SCROLL {scroll_mode.upper()} x{scroll_amount}', (10, 230),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
#         pyautogui.scroll(-scroll_amount)
#         last_action_time = current_time
#
#     # App toggles with hold (1, 2, 3 fingers) - only in gesture mode
#     if gesture_mode and count in [1, 2, 3]:
#         if last_count_sent != count or current_time - last_action_time > action_cooldown:
#             if hold_start is None:
#                 hold_start = current_time
#                 hold_count_sent = None
#             else:
#                 elapsed = current_time - hold_start
#                 if elapsed >= 0.8 and hold_count_sent != count:
#                     toggle_app(count)
#                     hold_count_sent = count
#                     last_count_sent = count
#                     last_action_time = current_time
#                     hold_start = None
#
#                 cv2.putText(img, f'HOLD {count}F ({elapsed:.1f}s)', (10, 260),
#                             cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
#     else:
#         if count not in [1, 2, 3]:
#             hold_start = None
#             hold_count_sent = None
#
#     return img, count, fingers, gesture_mode, scroll_mode
#
#
# # Window minimize
# def minimize_opencv_window(window_name):
#     """Minimize the OpenCV window to taskbar"""
#     if HAS_WIN32 and platform.system() == "Windows":
#         try:
#             hwnd = win32gui.FindWindow(None, window_name)
#             if hwnd:
#                 win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
#                 print("🔽 Window minimized! Press M to restore.")
#                 return True
#             else:
#                 print("❌ Window not found")
#                 return False
#         except Exception as e:
#             print(f"❌ Minimize failed: {e}")
#             return False
#     else:
#         print("⚠️ Minimize only works on Windows with pywin32")
#         return False
#
#
# def restore_opencv_window(window_name):
#     """Restore minimized window"""
#     if HAS_WIN32 and platform.system() == "Windows":
#         try:
#             hwnd = win32gui.FindWindow(None, window_name)
#             if hwnd:
#                 win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
#                 win32gui.SetForegroundWindow(hwnd)
#                 print("🔼 Window restored!")
#                 return True
#         except Exception as e:
#             print(f"❌ Restore failed: {e}")
#             return False
#     return False
#
#
# # ========== VIRTUAL PAINTER LOOP ==========
# def run_painter_loop():
#     global recognized_text, canvas_history, drawing_enabled, drawing_toggle_ready
#     global listening, listening_toggle_ready, stt_thread, current_language_name
#     global current_speech_language, target_language, language_toggle_ready
#     global text_box_enabled, text_box_toggle_ready
#
#     # Colors
#     WHITE = (255, 255, 255)
#     BLACK = (0, 0, 0)
#     RED = (0, 0, 255)
#     BLUE = (255, 0, 0)
#     YELLOW = (0, 255, 255)
#     GREEN = (0, 255, 0)
#     drawColor = RED
#     # Camera setup
#     cap = cv2.VideoCapture(0)
#     cap.set(3, 1280)
#     cap.set(4, 720)
#     ret, frame = cap.read()
#     height, width = frame.shape[:2] if ret else (720, 1280)
#
#     imgCanvas = np.zeros((height, width, 3), np.uint8)
#     pygame.init()
#     DISPLAYSURF = pygame.display.set_mode((width, height), flags=pygame.HIDDEN)
#     detector = htm.handDetector(detectionCon=0.65, trackCon=0.5)
#
#     xp, yp = 0, 0
#     smoothing_factor = 0.7
#     prev_x, prev_y = 0, 0
#     recognition_mode = "alphabet"
#     drawing_coords = []
#     is_drawing = False
#
#     # Brush size control
#     brushThickness = 25
#     MIN_BRUSH_SIZE = 5
#     MAX_BRUSH_SIZE = 100
#     brush_size_step = 5
#
#     # Minimize state tracking
#     is_minimized = False
#     minimize_toggle_ready = True
#
#     print("🚀 AIR WRITING + CURSOR + GESTURE + VOICE Started!")
#     print("🖱️  P=Drawing Toggle | C=Cursor Mode | G=Gesture Mode | M=Minimize | L=Voice | Q=Quit")
#     print("🎯 CURSOR: Index=Move, Thumb+Index=Click, Middle+Index=RightClick")
#     print("🎯 GESTURE: 1F=Notepad, 2F=Chrome, 3F=Explorer, THUMB=CloseTab (gesture mode only)")
#     print("📝 A=Alphabet, N=Number, W=Word, SHIFT=Recognize")
#
#     while True:
#         success, img = cap.read()
#         if not success:
#             continue
#
#         img = cv2.flip(img, 1)
#         img = detector.findHands(img)
#         lmList = detector.findPosition(img, draw=False)
#
#         # Text box toggle with 'B' key
#         if keyboard.is_pressed('b') and text_box_toggle_ready:
#             text_box_enabled = not text_box_enabled
#             text_box_toggle_ready = False
#             print(f"📦 TEXT BOX: {'ON' if text_box_enabled else 'OFF'}")
#             time.sleep(0.2)
#         elif not keyboard.is_pressed('b'):
#             text_box_toggle_ready = True
#
#         # Drawing toggle with 'P' key
#         if keyboard.is_pressed('p') and drawing_toggle_ready:
#             drawing_enabled = not drawing_enabled
#             drawing_toggle_ready = False
#             print(f"✏️ DRAWING MODE: {'ON' if drawing_enabled else 'OFF'}")
#             time.sleep(0.2)
#         elif not keyboard.is_pressed('p'):
#             drawing_toggle_ready = True
#
#         # STT toggle with 'L'
#         if keyboard.is_pressed('l') and listening_toggle_ready:
#             listening = not listening
#             listening_toggle_ready = False
#
#             if listening:
#                 print(f"🎙️ SPEECH-TO-TEXT: ON (listening in {current_language_name}...)")
#                 stt_thread = threading.Thread(target=speech_to_text_loop, daemon=True)
#                 stt_thread.start()
#             else:
#                 print("🔇 SPEECH-TO-TEXT: OFF (will stop after current phrase)")
#             time.sleep(0.3)
#         elif not keyboard.is_pressed('l'):
#             listening_toggle_ready = True
#
#         # Language switching with 'T' key (Telugu), 'H' key (Hindi), 'E' key (English)
#         if keyboard.is_pressed('t') and language_toggle_ready:
#             current_speech_language = supported_languages["Telugu"]
#             target_language = translation_codes["Telugu"]
#             current_language_name = "Telugu"
#             language_toggle_ready = False
#             print(f"🌐 Language switched to: Telugu ({current_speech_language})")
#             time.sleep(0.3)
#         elif keyboard.is_pressed('h') and language_toggle_ready:
#             current_speech_language = "hi-IN"  # Direct Hindi code
#             target_language = "hi"
#             current_language_name = "Hindi"
#             language_toggle_ready = False
#             print(f"🌐 Language switched to: Hindi (hi-IN)")
#             time.sleep(0.3)
#         elif keyboard.is_pressed('e') and language_toggle_ready:
#             current_speech_language = supported_languages["English"]
#             target_language = translation_codes["English"]
#             current_language_name = "English"
#             language_toggle_ready = False
#             print(f"🌐 Language switched to: English ({current_speech_language})")
#             time.sleep(0.3)
#         elif not keyboard.is_pressed('t') and not keyboard.is_pressed('h') and not keyboard.is_pressed('e'):
#             language_toggle_ready = True
#
#         # Process gestures and cursor
#         img, finger_count, fingers, gesture_mode, scroll_mode = process_gestures(img, lmList, detector)
#         img = process_cursor_control(img, lmList, detector, fingers)
#
#         # Left panel UI
#         cv2.rectangle(img, (10, 10), (430, 360), (40, 40, 40), -1)
#         cv2.putText(img, 'AIR WRITER PRO', (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
#         cv2.putText(img, f'Mode: {recognition_mode.upper()}', (20, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.6, GREEN, 2)
#         cv2.putText(img, f'Fingers: {finger_count} {fingers}', (20, 105), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
#
#         # Status indicators
#         gesture_color = (0, 255, 0) if gesture_mode else (100, 100, 100)
#         cursor_color = (255, 0, 255) if cursor_mode else (100, 100, 100)
#         drawing_color = (0, 255, 255) if drawing_enabled else (100, 100, 100)
#         stt_color = (0, 255, 0) if listening else (100, 100, 100)
#
#         cv2.putText(img, f'🎯 Gestures: {"ON" if gesture_mode else "OFF"}', (20, 135),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.6, gesture_color, 2)
#         cv2.putText(img, f'🖱️  Cursor: {"ON" if cursor_mode else "OFF"}', (20, 165),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.6, cursor_color, 2)
#         cv2.putText(img, f'✏️  Drawing: {"ON" if drawing_enabled else "OFF"}', (20, 195),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.6, drawing_color, 2)
#         cv2.putText(img, f'🎙️  Voice: {"ON" if listening else "OFF"} ({current_language_name})', (20, 225),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.6, stt_color, 2)
#         cv2.putText(img, f'📜 Scroll: {scroll_mode.upper()}', (20, 255),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)
#         cv2.putText(img, f'↩️  Undo: {len(canvas_history)}', (20, 285),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
#         cv2.putText(img, f'🖌️  Brush: {brushThickness}px', (20, 315),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 165, 0), 2)
#         cv2.putText(img, 'Index UP=Draw | DOWN=Move', (20, 345),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
#
#         # Text Box - Only show when enabled
#         if text_box_enabled:
#             text_display = recognized_text[-35:] if len(recognized_text) > 35 else recognized_text
#
#             # Dynamic rectangle coordinates
#             x2 = width - 10
#             x1 = x2 - 450  # Fixed width for simplicity
#             y1 = 10
#             y2 = y1 + 120
#
#             # Draw background and border
#             cv2.rectangle(img, (x1, y1), (x2, y2), (40, 40, 40), -1)
#             cv2.rectangle(img, (x1, y1), (x2, y2), GREEN, 2)
#
#             # Draw title (English only)
#             cv2.putText(img, 'RECOGNIZED TEXT:', (x1 + 10, y1 + 35),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
#
#             # For Unicode text, use PIL rendering
#             if any(ord(char) > 127 for char in text_display):  # Contains Unicode
#                 # Convert OpenCV image to PIL
#                 pil_img = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
#                 draw = ImageDraw.Draw(pil_img)
#
#                 # Try Unicode fonts based on language
#                 font = None
#                 if current_language_name == "Hindi":
#                     font_paths = [
#                         "fonts/mangal.ttf",
#                         "C:/Windows/Fonts/mangal.ttf",
#                         "C:/Windows/Fonts/arial.ttf"
#                     ]
#                 elif current_language_name == "Telugu":
#                     font_paths = [
#                         "C:/Windows/Fonts/vani.ttf",
#                         "C:/Windows/Fonts/gautami.ttf",
#                         "fonts/gautami.ttf",
#                         "C:/Windows/Fonts/arial.ttf"
#                     ]
#                 else:
#                     font_paths = ["C:/Windows/Fonts/arial.ttf"]
#
#                 for font_path in font_paths:
#                     try:
#                         if os.path.exists(font_path):
#                             font = ImageFont.truetype(font_path, 18)
#                             print(f"✅ Using font: {font_path} for {current_language_name}")
#                             break
#                     except Exception as e:
#                         print(f"❌ Font failed: {font_path} - {e}")
#                         continue
#
#                 if font is None:
#                     font = ImageFont.load_default()
#
#                 # Draw Unicode text
#                 draw.text((x1 + 10, y1 + 60), text_display, font=font, fill=(255, 255, 255))
#
#                 # Convert back to OpenCV
#                 img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
#             else:
#                 # Regular English text
#                 cv2.putText(img, text_display, (x1 + 10, y1 + 85),
#                             cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
#
#             # Character count (English only)
#             cv2.putText(img, f'Chars: {len(recognized_text)}', (x1 + 10, y1 + 115),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
#
#
#
#
# # Instructions - Bottom
#         cv2.rectangle(img, (10, height - 100), (width - 10, height - 10), (40, 40, 40), -1)
#         cv2.putText(img, "P=Drawing | B=TextBox | M=Minimize | C=Cursor | G=Gestures | L=Voice | T=Telugu | H=Hindi | E=English | A=Alphabet | N=Number | W=Word | SHIFT=Recognize | CTRL=Undo | 5=Clear",
#                     (20, height - 75), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
#         cv2.putText(img, "CURSOR: Thumb+Index=Click | Middle+Index=RightClick | GESTURE: THUMB=CloseTab | 1F=Notepad | 2F=Chrome | 3F=Explorer",
#                     (20, height - 50), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
#         cv2.putText(img, "4F=ScrollUp | 5F=ScrollDown | +/-=BrushSize | 1/2/3=ScrollSpeed | SPACE=Space | BACKSPACE=Delete | Q=Quit",
#                     (20, height - 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 200, 0), 1)
#
#         # Drawing logic
#         current_x, current_y = 0, 0
#         should_draw = False
#
#         if drawing_enabled and len(lmList) > 0 and not cursor_mode and not (gesture_mode and finger_count in [1, 2, 3, 4, 5]):
#             x1, y1 = lmList[8][1], lmList[8][2]
#             if prev_x == 0 and prev_y == 0:
#                 prev_x, prev_y = x1, y1
#             current_x = int(prev_x * smoothing_factor + x1 * (1 - smoothing_factor))
#             current_y = int(prev_y * smoothing_factor + y1 * (1 - smoothing_factor))
#             prev_x, prev_y = current_x, current_y
#
#             if fingers[1] == 1:
#                 should_draw = True
#                 cv2.circle(img, (current_x, current_y), 20, (0, 0, 255), 2)
#                 cv2.circle(img, (current_x, current_y), 8, (0, 0, 255), cv2.FILLED)
#             else:
#                 cv2.circle(img, (current_x, current_y), 15, (0, 255, 0), 2)
#                 cv2.circle(img, (current_x, current_y), 5, (0, 255, 0), cv2.FILLED)
#         else:
#             prev_x, prev_y = 0, 0
#
#         # Drawing execution
#         if should_draw and drawing_enabled:
#             drawing_coords.append((current_x, current_y))
#             if not is_drawing:
#                 is_drawing = True
#                 if drawing_coords:
#                     canvas_history.append(imgCanvas.copy())
#                     if len(canvas_history) > 15:
#                         canvas_history.pop(0)
#             if xp == 0 and yp == 0:
#                 xp, yp = current_x, current_y
#             movement = np.sqrt((current_x - xp)**2 + (current_y - yp)**2)
#             if movement > 2:
#                 cv2.line(img, (xp, yp), (current_x, current_y), drawColor, brushThickness)
#                 cv2.line(imgCanvas, (xp, yp), (current_x, current_y), drawColor, brushThickness)
#                 pygame.draw.line(DISPLAYSURF, WHITE, (xp, yp), (current_x, current_y), brushThickness)
#             xp, yp = current_x, current_y
#         else:
#             if is_drawing:
#                 is_drawing = False
#             xp, yp = 0, 0
#
#         # Keyboard controls
#         key_actions = {
#             'a': lambda: ("alphabet", "✅ Mode: ALPHABET"),
#             'n': lambda: ("number", "✅ Mode: NUMBER"),
#             'w': lambda: ("word", "✅ Mode: WORD"),
#             'r': lambda: (RED, "🔴 Red color"),
#             'y': lambda: (YELLOW, "🟡 Yellow color"),
#             'b': lambda: (BLUE, "🔵 Blue color")
#         }
#
#         for key, action in key_actions.items():
#             if keyboard.is_pressed(key) and key not in ['g', 'c', 'm', 'p', 'l']:
#                 result = action()
#                 if key in ['a', 'n', 'w']:
#                     recognition_mode = result[0]
#                 elif key in ['r', 'y', 'b']:
#                     drawColor = result[0]
#                 print(result[1])
#                 time.sleep(0.2)
#                 break
#
#         # Brush size controls
#         if keyboard.is_pressed('=') or keyboard.is_pressed('+'):
#             brushThickness = min(brushThickness + brush_size_step, MAX_BRUSH_SIZE)
#             print(f"🖌️ Brush size: {brushThickness}px")
#             time.sleep(0.2)
#
#         if keyboard.is_pressed('-'):
#             brushThickness = max(brushThickness - brush_size_step, MIN_BRUSH_SIZE)
#             print(f"🖌️ Brush size: {brushThickness}px")
#             time.sleep(0.2)
#
#         # Minimize/Restore with 'M' key
#         if keyboard.is_pressed('m') and minimize_toggle_ready:
#             minimize_toggle_ready = False
#             if not is_minimized:
#                 if minimize_opencv_window("AIR WRITER PRO - Cursor + Gestures + Recognition"):
#                     is_minimized = True
#             else:
#                 if restore_opencv_window("AIR WRITER PRO - Cursor + Gestures + Recognition"):
#                     is_minimized = False
#             time.sleep(0.3)
#         elif not keyboard.is_pressed('m'):
#             minimize_toggle_ready = True
#
#         # Undo
#         if keyboard.is_pressed('ctrl'):
#             if canvas_history:
#                 imgCanvas = canvas_history.pop().copy()
#                 pygame.draw.rect(DISPLAYSURF, BLACK, (0, 0, width, height))
#                 gray = cv2.cvtColor(imgCanvas, cv2.COLOR_BGR2GRAY)
#                 contours, _ = cv2.findContours(gray, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
#                 for contour in contours:
#                     for point in contour:
#                         x, y = point[0]
#                         pygame.draw.circle(DISPLAYSURF, WHITE, (x, y), 2)
#                 print("↩️ Undo")
#             time.sleep(0.3)
#
#         # Clear canvas
#         if keyboard.is_pressed('5'):
#             if drawing_coords:
#                 canvas_history.append(imgCanvas.copy())
#             imgCanvas = np.zeros((height, width, 3), np.uint8)
#             pygame.draw.rect(DISPLAYSURF, BLACK, (0, 0, width, height))
#             drawing_coords = []
#             xp, yp = 0, 0
#             is_drawing = False
#             print("🗑️ Canvas cleared")
#             time.sleep(0.3)
#
#         # Recognition (Gemini)
#         if keyboard.is_pressed('shift'):
#             if len(drawing_coords) > 8:
#                 print(f"🤖 Recognizing ({recognition_mode})...")
#                 x_coords = [p[0] for p in drawing_coords]
#                 y_coords = [p[1] for p in drawing_coords]
#                 rect_min_x = max(min(x_coords) - 15, 0)
#                 rect_max_x = min(max(x_coords) + 15, width)
#                 rect_min_y = max(min(y_coords) - 15, 0)
#                 rect_max_y = min(max(y_coords) + 15, height)
#                 drawn_char = imgCanvas[rect_min_y:rect_max_y, rect_min_x:rect_max_x]
#
#                 if drawn_char.size > 0:
#                     result = recognize_with_gemini(drawn_char, recognition_mode)
#                     if result != "?":
#                         recognized_text += result
#                         print(f"✅ Recognized: '{result}'")
#                         try:
#                             pyautogui.write(result, interval=0.05)
#                         except Exception as e:
#                             print(f"❌ Error typing: {e}")
#                     else:
#                         print("❌ Unclear - try again")
#
#                 canvas_history.append(imgCanvas.copy())
#                 imgCanvas = np.zeros((height, width, 3), np.uint8)
#                 pygame.draw.rect(DISPLAYSURF, BLACK, (0, 0, width, height))
#                 drawing_coords = []
#                 xp, yp = 0, 0
#                 is_drawing = False
#             else:
#                 print("⚠️ Draw something first!")
#             time.sleep(0.5)
#
#         # Space and Backspace
#         if keyboard.is_pressed('space'):
#             recognized_text += " "
#             pyautogui.press('space')
#             print("⌨️ Space added")
#             time.sleep(0.3)
#
#         if keyboard.is_pressed('backspace'):
#             if recognized_text:
#                 recognized_text = recognized_text[:-1]
#                 pyautogui.press('backspace')
#                 print("⌨️ Deleted character")
#             time.sleep(0.3)
#
#         # Canvas overlay
#         imgGray = cv2.cvtColor(imgCanvas, cv2.COLOR_BGR2GRAY)
#         _, imgInv = cv2.threshold(imgGray, 50, 255, cv2.THRESH_BINARY_INV)
#         imgInv = cv2.cvtColor(imgInv, cv2.COLOR_GRAY2BGR)
#         img = cv2.bitwise_and(img, imgInv)
#         img = cv2.bitwise_or(img, imgCanvas)
#
#         pygame.display.update()
#         yield img, lmList, cap, detector
#
#
# # ========== RUN APP ==========
# def main():
#     global listening
#
#     screen_info = pyautogui.size()
#     DISPLAY_WIDTH = screen_info.width
#     DISPLAY_HEIGHT = screen_info.height
#
#     print(f"🖥️ Screen Resolution: {DISPLAY_WIDTH}x{DISPLAY_HEIGHT}")
#
#     # Create fullscreen window
#     window_name = "AIR WRITER PRO - Cursor + Gestures + Recognition"
#     cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
#     cv2.setWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
#
#     painter = run_painter_loop()
#
#     try:
#         for img, lmList, cap, detector in painter:
#             if img is not None and len(img.shape) == 3 and img.shape[2] == 3:
#                 cv2.imshow(window_name, img)
#             else:
#                 print("⚠️ Invalid image for display")
#                 continue
#
#             # Only Q to quit
#             key = cv2.waitKey(1) & 0xFF
#             if key == ord('q'):
#                 print("👋 Quitting...")
#                 listening = False  # Stop STT loop
#                 cap.release()
#                 cv2.destroyAllWindows()
#                 pygame.quit()
#                 break
#     except KeyboardInterrupt:
#         print("\n👋 Interrupted by user")
#     finally:
#         try:
#             listening = False
#             cv2.destroyAllWindows()
#             pygame.quit()
#         except:
#             pass
#
#
# if __name__ == "__main__":
#     main()
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
# # # #air_writing_fixed.py
# # import cv2
# # import numpy as np
# # import HandTrackingModule as htm
# # import keyboard
# # import pygame
# # import time
# # import google.generativeai as genai
# # from PIL import Image
# # import pyautogui
# # import platform
# # import subprocess
# # import os
# #
# # # For window minimize functionality
# # try:
# #     import win32gui
# #     import win32con
# #     HAS_WIN32 = True
# # except ImportError:
# #     HAS_WIN32 = False
# #     print("⚠️ win32gui not installed. Install with: pip install pywin32")
# #
# # # ==================== GLOBAL STATE ====================
# # recognized_text = ""
# # canvas_history = []
# #
# # # Gesture control state
# # hold_start = None
# # hold_count_sent = None
# # last_count_sent = None
# # gesture_mode = False
# # gesture_toggle_ready = True
# # scroll_mode = 'medium'
# # last_action_time = 0
# # action_cooldown = 1.5
# #
# # # Cursor control state
# # cursor_mode = False
# # cursor_toggle_ready = True
# # prev_cursor_x, prev_cursor_y = 0, 0
# # click_ready = True
# # right_click_ready = True
# #
# # # *** ADDED BACK: Drawing toggle state ***
# # drawing_enabled = True  # Start with drawing ON by default
# # drawing_toggle_ready = True
# #
# # # Application state
# # app_states = {
# #     'notepad': None,
# #     'explorer': None
# # }
# #
# # # Window handle for minimize
# # opencv_window_handle = None
# #
# # # ==================== GEMINI CONFIG ====================
# # GEMINI_API_KEY = "AIzaSyDqX1f-rpLOBRLbWKlw-s3VQ7sPEenlKCw"
# # genai.configure(api_key=GEMINI_API_KEY)
# # model_gemini = genai.GenerativeModel('models/gemini-2.5-flash')
# # last_request_time = 0
# # MIN_REQUEST_INTERVAL = 4
# #
# # # ========== HANDWRITING RECOGNITION ==========
# # def recognize_with_gemini(image_array, recognition_mode="alphabet"):
# #     global last_request_time
# #     try:
# #         time_since_last = time.time() - last_request_time
# #         if time_since_last < MIN_REQUEST_INTERVAL:
# #             time.sleep(MIN_REQUEST_INTERVAL - time_since_last)
# #
# #         pil_img = Image.fromarray(cv2.cvtColor(image_array, cv2.COLOR_BGR2RGB))
# #
# #         if recognition_mode == "alphabet":
# #             prompt = "Look at this handwritten character. Reply with ONLY one letter (a-z). Just the single letter, nothing else."
# #         elif recognition_mode == "number":
# #             prompt = "Look at this handwritten number. Reply with ONLY the full number (can be multiple digits). Just the number, nothing else."
# #         elif recognition_mode == "word":
# #             prompt = "Look at this handwritten word. Reply with ONLY the complete word you see. Just the word, nothing else."
# #         else:
# #             prompt = "Look at this handwritten text. Reply with what you see."
# #
# #         response = model_gemini.generate_content([prompt, pil_img])
# #         last_request_time = time.time()
# #         result = response.text.strip().lower()
# #         return result if result else "?"
# #     except Exception as e:
# #         print(f"❌ Gemini Error: {str(e)}")
# #         return "?"
# #
# # # ========== APP MANAGEMENT ==========
# # def close_app(app_name):
# #     try:
# #         if app_name == 'notepad':
# #             if app_states['notepad'] and app_states['notepad'].poll() is None:
# #                 app_states['notepad'].terminate()
# #                 app_states['notepad'] = None
# #                 print("❌ Notepad closed!")
# #         elif app_name == 'explorer':
# #             pyautogui.hotkey('alt', 'f4')
# #             time.sleep(0.3)
# #             app_states['explorer'] = None
# #             print("❌ Explorer closed!")
# #     except Exception as e:
# #         print(f"Close failed for {app_name}: {e}")
# #
# # def toggle_app(count):
# #     """
# #     1 finger: toggle Notepad
# #     2 fingers: Open Chrome
# #     3 fingers: toggle Explorer
# #     """
# #     if count == 1:
# #         if app_states['notepad'] is None or app_states['notepad'].poll() is not None:
# #             app_states['notepad'] = subprocess.Popen(
# #                 ["notepad.exe"] if platform.system() == "Windows" else ["gedit"]
# #             )
# #             print("🖊️ Notepad opened!")
# #         else:
# #             close_app('notepad')
# #
# #     elif count == 2:
# #         try:
# #             if platform.system() == "Windows":
# #                 chrome_paths = [
# #                     "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
# #                     "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
# #                     os.path.expanduser("~\\AppData\\Local\\Google\\Chrome\\Application\\chrome.exe")
# #                 ]
# #                 chrome_opened = False
# #                 for path in chrome_paths:
# #                     if os.path.exists(path):
# #                         subprocess.Popen([path])
# #                         print("🌐 Chrome opened!")
# #                         chrome_opened = True
# #                         break
# #                 if not chrome_opened:
# #                     print("❌ Chrome not found.")
# #             elif platform.system() == "Darwin":
# #                 subprocess.Popen(["open", "-a", "Google Chrome"])
# #                 print("🌐 Chrome opened!")
# #             else:
# #                 subprocess.Popen(["google-chrome"])
# #                 print("🌐 Chrome opened!")
# #         except Exception as e:
# #             print(f"❌ Chrome open failed: {e}")
# #
# #     elif count == 3:
# #         if app_states['explorer'] is None:
# #             if platform.system() == "Windows":
# #                 app_states['explorer'] = subprocess.Popen(["explorer.exe", "."])
# #             else:
# #                 app_states['explorer'] = subprocess.Popen(["xdg-open", "."])
# #             time.sleep(0.5)
# #             print("📁 Explorer opened!")
# #         else:
# #             close_app('explorer')
# #
# # # *** FIXED: Thumb close only works in gesture mode ***
# # def close_with_thumb(fingers, lmList):
# #     """Close active TAB when only thumb is up - ONLY IN GESTURE MODE"""
# #     if fingers == [1, 0, 0, 0, 0] and len(lmList) > 0:
# #         pyautogui.hotkey('ctrl', 'w')
# #         print("👍❌ THUMB CLOSE - Tab closed!")
# #         time.sleep(0.8)
# #         return True
# #     return False
# #
# # # *** FIXED: Natural cursor movement (follows hand direction) ***
# # def process_cursor_control(img, lmList, detector, fingers):
# #     global cursor_mode, cursor_toggle_ready, prev_cursor_x, prev_cursor_y
# #     global click_ready, right_click_ready
# #
# #     # Toggle cursor mode with 'C' key
# #     if keyboard.is_pressed('c') and cursor_toggle_ready:
# #         cursor_mode = not cursor_mode
# #         cursor_toggle_ready = False
# #         print(f"🖱️ CURSOR MODE: {'ON' if cursor_mode else 'OFF'}")
# #         if cursor_mode:
# #             print("   (Gesture mode auto-disabled)")
# #         time.sleep(0.2)
# #     elif not keyboard.is_pressed('c'):
# #         cursor_toggle_ready = True
# #
# #     if not cursor_mode or len(lmList) == 0:
# #         return img
# #
# #     # Get screen dimensions
# #     screen_width, screen_height = pyautogui.size()
# #     cam_height, cam_width = img.shape[:2]
# #
# #     # Use index finger tip (landmark 8) for cursor
# #     index_x, index_y = lmList[8][1], lmList[8][2]
# #
# #     # *** MAXIMUM SPEED: All PyAutoGUI delays disabled ***
# #     pyautogui.FAILSAFE = False
# #     pyautogui.PAUSE = 0
# #     pyautogui.MINIMUM_DURATION = 0
# #     pyautogui.MINIMUM_SLEEP = 0
# #
# #     # Define tracking area
# #     margin = 80
# #
# #     # *** FIX: Correct mapping - hand left = cursor left, hand right = cursor right ***
# #     screen_x = np.interp(index_x, [margin, cam_width - margin], [0, screen_width])
# #     screen_y = np.interp(index_y, [margin, cam_height - margin], [0, screen_height])
# #
# #     # Convert to int
# #     screen_x = int(screen_x)
# #     screen_y = int(screen_y)
# #
# #     # Clamp to screen bounds
# #     screen_x = max(0, min(screen_width - 1, screen_x))
# #     screen_y = max(0, min(screen_height - 1, screen_y))
# #
# #     # *** INSTANT MOVE: No delays ***
# #     pyautogui.moveTo(screen_x, screen_y, duration=0, _pause=False)
# #
# #     # Click detection
# #     if len(lmList) >= 9:
# #         thumb_x, thumb_y = lmList[4][1], lmList[4][2]
# #         distance_thumb_index = np.sqrt((thumb_x - index_x)**2 + (thumb_y - index_y)**2)
# #
# #         # Left Click
# #         if distance_thumb_index < 35 and click_ready:
# #             pyautogui.click(duration=0, _pause=False)
# #             cv2.putText(img, "CLICK!", (index_x + 20, index_y - 20),
# #                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
# #             click_ready = False
# #             print("🖱️ Click!")
# #         elif distance_thumb_index > 50:
# #             click_ready = True
# #
# #         # Right Click
# #         if len(lmList) >= 13:
# #             middle_x, middle_y = lmList[12][1], lmList[12][2]
# #             distance_middle_index = np.sqrt((middle_x - index_x)**2 + (middle_y - index_y)**2)
# #
# #             if distance_middle_index < 35 and right_click_ready and distance_thumb_index > 50:
# #                 pyautogui.rightClick(duration=0, _pause=False)
# #                 cv2.putText(img, "RIGHT!", (index_x + 20, index_y + 30),
# #                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2)
# #                 right_click_ready = False
# #                 print("🖱️ Right Click!")
# #             elif distance_middle_index > 50:
# #                 right_click_ready = True
# #
# #     # Visual feedback
# #     cv2.circle(img, (index_x, index_y), 12, (255, 0, 255), cv2.FILLED)
# #     cv2.circle(img, (index_x, index_y), 18, (255, 255, 0), 2)
# #     cv2.putText(img, f"({screen_x},{screen_y})", (index_x + 25, index_y - 10),
# #                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
# #
# #     return img
# #
# # # ========== GESTURE PROCESSING ==========
# # def process_gestures(img, lmList, detector):
# #     global hold_start, hold_count_sent, last_count_sent, gesture_mode, gesture_toggle_ready
# #     global scroll_mode, last_action_time, action_cooldown, cursor_mode
# #
# #     current_time = time.time()
# #
# #     # Gesture mode toggle (auto-disable if cursor mode is on)
# #     if keyboard.is_pressed('g') and gesture_toggle_ready:
# #         if not cursor_mode:
# #             gesture_mode = not gesture_mode
# #             gesture_toggle_ready = False
# #             print(f"🎯 GESTURE MODE: {'ON' if gesture_mode else 'OFF'}")
# #         else:
# #             print("⚠️ Disable cursor mode first (press C)")
# #             gesture_toggle_ready = False
# #     elif not keyboard.is_pressed('g'):
# #         gesture_toggle_ready = True
# #
# #     # Auto-disable gesture mode if cursor mode is on
# #     if cursor_mode and gesture_mode:
# #         gesture_mode = False
# #
# #     # Scroll mode selection
# #     if keyboard.is_pressed('1'):
# #         scroll_mode = 'slow'
# #         print("🐌 SCROLL MODE: SLOW")
# #         time.sleep(0.3)
# #     if keyboard.is_pressed('2'):
# #         scroll_mode = 'medium'
# #         print("⚡ SCROLL MODE: MEDIUM")
# #         time.sleep(0.3)
# #     if keyboard.is_pressed('3'):
# #         scroll_mode = 'fast'
# #         print("🚀 SCROLL MODE: FAST")
# #         time.sleep(0.3)
# #
# #     # Finger detection
# #     if len(lmList) == 0:
# #         fingers = [0, 0, 0, 0, 0]
# #         count = 0
# #         hold_start = None
# #         hold_count_sent = None
# #     else:
# #         fingers = detector.fingersUp()
# #         count = sum(1 for f in fingers if f == 1)
# #
# #         # *** FIXED: Thumb close ONLY works in gesture mode ***
# #         if gesture_mode and fingers == [1, 0, 0, 0, 0]:
# #             if current_time - last_action_time > 1.0:
# #                 if close_with_thumb(fingers, lmList):
# #                     last_action_time = current_time
# #
# #     # Scrolling (4 or 5 fingers)
# #     scroll_amounts = {'slow': 10, 'medium': 35, 'fast': 100}
# #     scroll_amount = scroll_amounts[scroll_mode]
# #
# #     if count == 4 and current_time - last_action_time > 0.2:
# #         cv2.putText(img, f'↑ SCROLL {scroll_mode.upper()} x{scroll_amount}', (10, 230),
# #                     cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
# #         pyautogui.scroll(scroll_amount)
# #         last_action_time = current_time
# #     elif count == 5 and current_time - last_action_time > 0.2:
# #         cv2.putText(img, f'↓ SCROLL {scroll_mode.upper()} x{scroll_amount}', (10, 230),
# #                     cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
# #         pyautogui.scroll(-scroll_amount)
# #         last_action_time = current_time
# #
# #     # App toggles with hold (1, 2, 3 fingers) - only in gesture mode
# #     if gesture_mode and count in [1, 2, 3]:
# #         if last_count_sent != count or current_time - last_action_time > action_cooldown:
# #             if hold_start is None:
# #                 hold_start = current_time
# #                 hold_count_sent = None
# #             else:
# #                 elapsed = current_time - hold_start
# #                 if elapsed >= 0.8 and hold_count_sent != count:
# #                     toggle_app(count)
# #                     hold_count_sent = count
# #                     last_count_sent = count
# #                     last_action_time = current_time
# #                     hold_start = None
# #
# #                 cv2.putText(img, f'HOLD {count}F ({elapsed:.1f}s)', (10, 260),
# #                             cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
# #     else:
# #         if count not in [1, 2, 3]:
# #             hold_start = None
# #             hold_count_sent = None
# #
# #     return img, count, fingers, gesture_mode, scroll_mode
# #
# # # *** NEW: Window minimize function ***
# # def minimize_opencv_window(window_name):
# #     """Minimize the OpenCV window to taskbar"""
# #     if HAS_WIN32 and platform.system() == "Windows":
# #         try:
# #             hwnd = win32gui.FindWindow(None, window_name)
# #             if hwnd:
# #                 win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
# #                 print("🔽 Window minimized! Press M to restore.")
# #                 return True
# #             else:
# #                 print("❌ Window not found")
# #                 return False
# #         except Exception as e:
# #             print(f"❌ Minimize failed: {e}")
# #             return False
# #     else:
# #         print("⚠️ Minimize only works on Windows with pywin32")
# #         return False
# #
# # def restore_opencv_window(window_name):
# #     """Restore minimized window"""
# #     if HAS_WIN32 and platform.system() == "Windows":
# #         try:
# #             hwnd = win32gui.FindWindow(None, window_name)
# #             if hwnd:
# #                 win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
# #                 win32gui.SetForegroundWindow(hwnd)
# #                 print("🔼 Window restored!")
# #                 return True
# #         except Exception as e:
# #             print(f"❌ Restore failed: {e}")
# #             return False
# #     return False
# #
# # # ========== VIRTUAL PAINTER LOOP ==========
# # def run_painter_loop():
# #     global recognized_text, canvas_history, drawing_enabled, drawing_toggle_ready
# #
# #     # Colors
# #     WHITE = (255, 255, 255)
# #     BLACK = (0, 0, 0)
# #     RED = (0, 0, 255)
# #     BLUE = (255, 0, 0)
# #     YELLOW = (0, 255, 255)
# #     GREEN = (0, 255, 0)
# #     drawColor = RED
# #
# #     # Camera setup
# #     cap = cv2.VideoCapture(3)
# #     cap.set(3, 1280)
# #     cap.set(4, 720)
# #     ret, frame = cap.read()
# #     height, width = frame.shape[:2] if ret else (720, 1280)
# #
# #     imgCanvas = np.zeros((height, width, 3), np.uint8)
# #     pygame.init()
# #     DISPLAYSURF = pygame.display.set_mode((width, height), flags=pygame.HIDDEN)
# #     detector = htm.handDetector(detectionCon=0.65, trackCon=0.5)
# #
# #     xp, yp = 0, 0
# #     smoothing_factor = 0.7
# #     prev_x, prev_y = 0, 0
# #     recognition_mode = "alphabet"
# #     drawing_coords = []
# #     is_drawing = False
# #
# #     # Brush size control
# #     brushThickness = 25
# #     MIN_BRUSH_SIZE = 5
# #     MAX_BRUSH_SIZE = 100
# #     brush_size_step = 5
# #
# #     # Minimize state tracking
# #     is_minimized = False
# #     minimize_toggle_ready = True
# #
# #     print("🚀 AIR WRITING + CURSOR + GESTURE CONTROL Started!")
# #     print("🖱️  P=Drawing Toggle | C=Cursor Mode | G=Gesture Mode | M=Minimize | Q=Quit")
# #     print("🎯 CURSOR: Index=Move, Thumb+Index=Click, Middle+Index=RightClick")
# #     print("🎯 GESTURE: 1F=Notepad, 2F=Chrome, 3F=Explorer, THUMB=CloseTab (gesture mode only)")
# #     print("📝 A=Alphabet, N=Number, W=Word, SHIFT=Recognize")
# #
# #     while True:
# #         success, img = cap.read()
# #         if not success:
# #             continue
# #
# #         img = cv2.flip(img, 1)
# #         img = detector.findHands(img)
# #         lmList = detector.findPosition(img, draw=False)
# #
# #         # *** ADDED BACK: Drawing toggle with 'P' key ***
# #         if keyboard.is_pressed('p') and drawing_toggle_ready:
# #             drawing_enabled = not drawing_enabled
# #             drawing_toggle_ready = False
# #             print(f"✏️ DRAWING MODE: {'ON' if drawing_enabled else 'OFF'}")
# #             time.sleep(0.2)
# #         elif not keyboard.is_pressed('p'):
# #             drawing_toggle_ready = True
# #
# #         # Process gestures and cursor
# #         img, finger_count, fingers, gesture_mode, scroll_mode = process_gestures(img, lmList, detector)
# #         img = process_cursor_control(img, lmList, detector, fingers)
# #
# #         # Left panel UI
# #         cv2.rectangle(img, (10, 10), (420, 340), (40, 40, 40), -1)
# #         cv2.putText(img, 'AIR WRITER PRO', (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
# #         cv2.putText(img, f'Mode: {recognition_mode.upper()}', (20, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.6, GREEN, 2)
# #         cv2.putText(img, f'Fingers: {finger_count} {fingers}', (20, 105), cv2.FONT_HERSHEY_SIMPLEX, 0.5, WHITE, 1)
# #
# #         # Status indicators
# #         gesture_color = (0, 255, 0) if gesture_mode else (100, 100, 100)
# #         cursor_color = (255, 0, 255) if cursor_mode else (100, 100, 100)
# #         drawing_color = (0, 255, 255) if drawing_enabled else (100, 100, 100)
# #
# #         cv2.putText(img, f'🎯 Gestures: {"ON" if gesture_mode else "OFF"}', (20, 135),
# #                     cv2.FONT_HERSHEY_SIMPLEX, 0.6, gesture_color, 2)
# #         cv2.putText(img, f'🖱️  Cursor: {"ON" if cursor_mode else "OFF"}', (20, 165),
# #                     cv2.FONT_HERSHEY_SIMPLEX, 0.6, cursor_color, 2)
# #         # *** ADDED: Drawing status display ***
# #         cv2.putText(img, f'✏️  Drawing: {"ON" if drawing_enabled else "OFF"}', (20, 195),
# #                     cv2.FONT_HERSHEY_SIMPLEX, 0.6, drawing_color, 2)
# #         cv2.putText(img, f'📜 Scroll: {scroll_mode.upper()}', (20, 225),
# #                     cv2.FONT_HERSHEY_SIMPLEX, 0.5, YELLOW, 2)
# #         cv2.putText(img, f'↩️  Undo: {len(canvas_history)}', (20, 255),
# #                     cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
# #         cv2.putText(img, f'🖌️  Brush: {brushThickness}px', (20, 285),
# #                     cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 165, 0), 2)
# #         cv2.putText(img, 'Index UP=Draw | DOWN=Move', (20, 315),
# #                     cv2.FONT_HERSHEY_SIMPLEX, 0.4, WHITE, 1)
# #
# #         # Text Box
# #         text_display = recognized_text[-35:] if len(recognized_text) > 35 else recognized_text
# #         cv2.rectangle(img, (width-450, 10), (width-10, 130), (40, 40, 40), -1)
# #         cv2.rectangle(img, (width-450, 10), (width-10, 130), GREEN, 2)
# #         cv2.putText(img, 'RECOGNIZED TEXT:', (width-440, 45),
# #                     cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
# #         cv2.putText(img, f'{text_display}', (width-440, 85),
# #                     cv2.FONT_HERSHEY_SIMPLEX, 0.7, WHITE, 2)
# #         cv2.putText(img, f'Chars: {len(recognized_text)}', (width-440, 115),
# #                     cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
# #
# #         # Instructions - Bottom
# #         cv2.rectangle(img, (10, height-100), (width-10, height-10), (40, 40, 40), -1)
# #         cv2.putText(img, "P=Drawing | M=Minimize | C=Cursor | G=Gestures | A=Alphabet | N=Number | W=Word | SHIFT=Recognize | CTRL=Undo | 5=Clear",
# #                     (20, height-75), cv2.FONT_HERSHEY_SIMPLEX, 0.5, YELLOW, 1)
# #         cv2.putText(img, "CURSOR: Thumb+Index=Click | Middle+Index=RightClick | GESTURE: THUMB=CloseTab | 1F=Notepad | 2F=Chrome | 3F=Explorer",
# #                     (20, height-50), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
# #         cv2.putText(img, "4F=ScrollUp | 5F=ScrollDown | +/-=BrushSize | 1/2/3=ScrollSpeed | SPACE=Space | BACKSPACE=Delete | Q=Quit",
# #                     (20, height-25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 200, 0), 1)
# #
# #         # *** MODIFIED: Drawing logic (only when drawing_enabled is True) ***
# #         current_x, current_y = 0, 0
# #         should_draw = False
# #
# #         if drawing_enabled and len(lmList) > 0 and not cursor_mode and not (gesture_mode and finger_count in [1, 2, 3, 4, 5]):
# #             x1, y1 = lmList[8][1], lmList[8][2]
# #             if prev_x == 0 and prev_y == 0:
# #                 prev_x, prev_y = x1, y1
# #             current_x = int(prev_x * smoothing_factor + x1 * (1 - smoothing_factor))
# #             current_y = int(prev_y * smoothing_factor + y1 * (1 - smoothing_factor))
# #             prev_x, prev_y = current_x, current_y
# #
# #             if fingers[1] == 1:
# #                 should_draw = True
# #                 cv2.circle(img, (current_x, current_y), 20, (0, 0, 255), 2)
# #                 cv2.circle(img, (current_x, current_y), 8, (0, 0, 255), cv2.FILLED)
# #             else:
# #                 cv2.circle(img, (current_x, current_y), 15, (0, 255, 0), 2)
# #                 cv2.circle(img, (current_x, current_y), 5, (0, 255, 0), cv2.FILLED)
# #         else:
# #             prev_x, prev_y = 0, 0
# #
# #         # Drawing execution
# #         if should_draw and drawing_enabled:
# #             drawing_coords.append((current_x, current_y))
# #             if not is_drawing:
# #                 is_drawing = True
# #                 if drawing_coords:
# #                     canvas_history.append(imgCanvas.copy())
# #                     if len(canvas_history) > 15:
# #                         canvas_history.pop(0)
# #             if xp == 0 and yp == 0:
# #                 xp, yp = current_x, current_y
# #             movement = np.sqrt((current_x - xp)**2 + (current_y - yp)**2)
# #             if movement > 2:
# #                 cv2.line(img, (xp, yp), (current_x, current_y), drawColor, brushThickness)
# #                 cv2.line(imgCanvas, (xp, yp), (current_x, current_y), drawColor, brushThickness)
# #                 pygame.draw.line(DISPLAYSURF, WHITE, (xp, yp), (current_x, current_y), brushThickness)
# #             xp, yp = current_x, current_y
# #         else:
# #             if is_drawing:
# #                 is_drawing = False
# #             xp, yp = 0, 0
# #
# #         # Keyboard controls
# #         key_actions = {
# #             'a': lambda: ("alphabet", "✅ Mode: ALPHABET"),
# #             'n': lambda: ("number", "✅ Mode: NUMBER"),
# #             'w': lambda: ("word", "✅ Mode: WORD"),
# #             'r': lambda: (RED, "🔴 Red color"),
# #             'y': lambda: (YELLOW, "🟡 Yellow color"),
# #             'b': lambda: (BLUE, "🔵 Blue color")
# #         }
# #
# #         for key, action in key_actions.items():
# #             if keyboard.is_pressed(key) and key not in ['g', 'c', 'm', 'p']:
# #                 result = action()
# #                 if key in ['a', 'n', 'w']:
# #                     recognition_mode = result[0]
# #                 elif key in ['r', 'y', 'b']:
# #                     drawColor = result[0]
# #                 print(result[1])
# #                 time.sleep(0.2)
# #                 break
# #
# #         # Brush size controls
# #         if keyboard.is_pressed('=') or keyboard.is_pressed('+'):
# #             brushThickness = min(brushThickness + brush_size_step, MAX_BRUSH_SIZE)
# #             print(f"🖌️ Brush size: {brushThickness}px")
# #             time.sleep(0.2)
# #
# #         if keyboard.is_pressed('-'):
# #             brushThickness = max(brushThickness - brush_size_step, MIN_BRUSH_SIZE)
# #             print(f"🖌️ Brush size: {brushThickness}px")
# #             time.sleep(0.2)
# #
# #         # Minimize/Restore with 'M' key
# #         if keyboard.is_pressed('m') and minimize_toggle_ready:
# #             minimize_toggle_ready = False
# #             if not is_minimized:
# #                 if minimize_opencv_window("AIR WRITER PRO - Cursor + Gestures + Recognition"):
# #                     is_minimized = True
# #             else:
# #                 if restore_opencv_window("AIR WRITER PRO - Cursor + Gestures + Recognition"):
# #                     is_minimized = False
# #             time.sleep(0.3)
# #         elif not keyboard.is_pressed('m'):
# #             minimize_toggle_ready = True
# #
# #         # Undo
# #         if keyboard.is_pressed('ctrl'):
# #             if canvas_history:
# #                 imgCanvas = canvas_history.pop().copy()
# #                 pygame.draw.rect(DISPLAYSURF, BLACK, (0, 0, width, height))
# #                 gray = cv2.cvtColor(imgCanvas, cv2.COLOR_BGR2GRAY)
# #                 contours, _ = cv2.findContours(gray, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
# #                 for contour in contours:
# #                     for point in contour:
# #                         x, y = point[0]
# #                         pygame.draw.circle(DISPLAYSURF, WHITE, (x, y), 2)
# #                 print("↩️ Undo")
# #             time.sleep(0.3)
# #
# #         # Clear canvas
# #         if keyboard.is_pressed('5'):
# #             if drawing_coords:
# #                 canvas_history.append(imgCanvas.copy())
# #             imgCanvas = np.zeros((height, width, 3), np.uint8)
# #             pygame.draw.rect(DISPLAYSURF, BLACK, (0, 0, width, height))
# #             drawing_coords = []
# #             xp, yp = 0, 0
# #             is_drawing = False
# #             print("🗑️ Canvas cleared")
# #             time.sleep(0.3)
# #
# #         # Recognition
# #         if keyboard.is_pressed('shift'):
# #             if len(drawing_coords) > 8:
# #                 print(f"🤖 Recognizing ({recognition_mode})...")
# #                 x_coords = [p[0] for p in drawing_coords]
# #                 y_coords = [p[1] for p in drawing_coords]
# #                 rect_min_x = max(min(x_coords) - 15, 0)
# #                 rect_max_x = min(max(x_coords) + 15, width)
# #                 rect_min_y = max(min(y_coords) - 15, 0)
# #                 rect_max_y = min(max(y_coords) + 15, height)
# #                 drawn_char = imgCanvas[rect_min_y:rect_max_y, rect_min_x:rect_max_x]
# #
# #                 if drawn_char.size > 0:
# #                     result = recognize_with_gemini(drawn_char, recognition_mode)
# #                     if result != "?":
# #                         recognized_text += result
# #                         print(f"✅ Recognized: '{result}'")
# #                         try:
# #                             pyautogui.write(result, interval=0.05)
# #                         except Exception as e:
# #                             print(f"❌ Error typing: {e}")
# #                     else:
# #                         print("❌ Unclear - try again")
# #
# #                 canvas_history.append(imgCanvas.copy())
# #                 imgCanvas = np.zeros((height, width, 3), np.uint8)
# #                 pygame.draw.rect(DISPLAYSURF, BLACK, (0, 0, width, height))
# #                 drawing_coords = []
# #                 xp, yp = 0, 0
# #                 is_drawing = False
# #             else:
# #                 print("⚠️ Draw something first!")
# #             time.sleep(0.5)
# #
# #         # Space and Backspace
# #         if keyboard.is_pressed('space'):
# #             recognized_text += " "
# #             pyautogui.press('space')
# #             print("⌨️ Space added")
# #             time.sleep(0.3)
# #
# #         if keyboard.is_pressed('backspace'):
# #             if recognized_text:
# #                 recognized_text = recognized_text[:-1]
# #                 pyautogui.press('backspace')
# #                 print("⌨️ Deleted character")
# #             time.sleep(0.3)
# #
# #         # Canvas overlay
# #         imgGray = cv2.cvtColor(imgCanvas, cv2.COLOR_BGR2GRAY)
# #         _, imgInv = cv2.threshold(imgGray, 50, 255, cv2.THRESH_BINARY_INV)
# #         imgInv = cv2.cvtColor(imgInv, cv2.COLOR_GRAY2BGR)
# #         img = cv2.bitwise_and(img, imgInv)
# #         img = cv2.bitwise_or(img, imgCanvas)
# #
# #         pygame.display.update()
# #         yield img, lmList, cap, detector
# #
# # # ========== RUN APP ==========
# # def main():
# #     screen_info = pyautogui.size()
# #     DISPLAY_WIDTH = screen_info.width
# #     DISPLAY_HEIGHT = screen_info.height
# #
# #     print(f"🖥️ Screen Resolution: {DISPLAY_WIDTH}x{DISPLAY_HEIGHT}")
# #
# #     # Create fullscreen window
# #     window_name = "AIR WRITER PRO - Cursor + Gestures + Recognition"
# #     cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
# #     cv2.setWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
# #
# #     painter = run_painter_loop()
# #
# #     try:
# #         for img, lmList, cap, detector in painter:
# #             if img is not None and len(img.shape) == 3 and img.shape[2] == 3:
# #                 cv2.imshow(window_name, img)
# #             else:
# #                 print("⚠️ Invalid image for display")
# #                 continue
# #
# #             # Only Q to quit
# #             key = cv2.waitKey(1) & 0xFF
# #             if key == ord('q'):
# #                 print("👋 Quitting...")
# #                 cap.release()
# #                 cv2.destroyAllWindows()
# #                 pygame.quit()
# #                 break
# #     except KeyboardInterrupt:
# #         print("\n👋 Interrupted by user")
# #     finally:
# #         try:
# #             cv2.destroyAllWindows()
# #             pygame.quit()
# #         except:
# #             pass
# #
# # if __name__ == "__main__":
# #     main()
# #
# #
# #
# #
# #
# #
# #
# #
# #
# #
# #
# #
# #
# #
# #
# #
# #
# #
# #
# #
# #
# #