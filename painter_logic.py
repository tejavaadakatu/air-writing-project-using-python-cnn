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
# # import webbrowser

# # # ==================== GLOBAL STATE ====================   
# # recognized_text = ""
# # canvas_history = []

# # # Gesture control state
# # hold_start = None
# # hold_count_sent = None
# # last_count_sent = None
# # gesture_mode = False
# # gesture_toggle_ready = True
# # scroll_mode = 'medium'  # Default to medium
# # last_action_time = 0
# # action_cooldown = 1.5

# # # Track open apps
# # app_states = {
# #     'notepad': None,
# #     'chrome': False,
# #     'explorer': None
# # }

# # # ==================== GEMINI CONFIG ====================
# # GEMINI_API_KEY = "AIzaSyDqX1f-rpLOBRLbWKlw-s3VQ7sPEenlKCw"
# # genai.configure(api_key=GEMINI_API_KEY)
# # model_gemini = genai.GenerativeModel('models/gemini-2.5-flash')
# # last_request_time = 0
# # MIN_REQUEST_INTERVAL = 4

# # # ==================== FUNCTIONS ====================
# # def recognize_with_gemini(image_array, recognition_mode="alphabet"):
# #     global last_request_time
    
# #     try:
# #         time_since_last = time.time() - last_request_time
# #         if time_since_last < MIN_REQUEST_INTERVAL:
# #             wait_time = MIN_REQUEST_INTERVAL - time_since_last
# #             print(f"⏳ Waiting {wait_time:.1f}s...")
# #             time.sleep(wait_time)
        
# #         pil_img = Image.fromarray(cv2.cvtColor(image_array, cv2.COLOR_BGR2RGB))
        
# #         if recognition_mode == "alphabet":
# #             prompt = "Look at this handwritten character. Reply with ONLY one letter (a-z). Just the single letter, nothing else."
# #         elif recognition_mode == "number":
# #             prompt = "Look at this handwritten digit. Reply with ONLY one number (0-9). Just the single digit, nothing else."
# #         elif recognition_mode == "word":
# #             prompt = "Look at this handwritten word. Reply with ONLY the complete word you see. Just the word, nothing else."
# #         else:
# #             prompt = "Look at this handwritten text. Reply with what you see."
        
# #         response = model_gemini.generate_content([prompt, pil_img])
# #         last_request_time = time.time()
        
# #         result = response.text.strip().lower()
        
# #         if recognition_mode in ["alphabet", "number"]:
# #             return result[0] if result else "?"
# #         else:
# #             return result if result else "?"
        
# #     except Exception as e:
# #         print(f"❌ Error: {str(e)[:100]}")
# #         return "?"

# # def type_to_notepad(text):
# #     try:
# #         pyautogui.write(text, interval=0.05)
# #         print(f"⌨️ Typed: '{text}'")
# #     except Exception as e:
# #         print(f"❌ Error typing: {e}")

# # def close_app(app_name):
# #     """Close specific app (notepad/explorer only)"""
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


# # # def close_app(app_name):
# # #     """Close specific app"""
# # #     try:
# # #         if app_name == 'notepad':
# # #             if app_states['notepad'] and app_states['notepad'].poll() is None:
# # #                 app_states['notepad'].terminate()
# # #                 app_states['notepad'] = None
# # #                 print("❌ Notepad closed!")
                
# # #         elif app_name == 'chrome':
# # #             pyautogui.hotkey('alt', 'f4')
# # #             time.sleep(0.3)
# # #             app_states['chrome'] = False
# # #             print("❌ Chrome closed!")
            
# # #         elif app_name == 'explorer':
# # #             pyautogui.hotkey('alt', 'f4')
# # #             time.sleep(0.3)
# # #             app_states['explorer'] = None
# # #             print("❌ Explorer closed!")
            
# # #     except Exception as e:
# # #         print(f"Close failed for {app_name}: {e}")

# # def toggle_app(count):
# #     """2 fingers = CLOSE ANY ACTIVE WINDOW | 1 finger = Notepad toggle | 3 finger = Explorer toggle"""
# #     if count == 1:
# #         if app_states['notepad'] is None or app_states['notepad'].poll() is not None:
# #             app_states['notepad'] = subprocess.Popen(
# #                 ["notepad.exe"] if platform.system() == "Windows" else ["gedit"]
# #             )
# #             print("🖊️ Notepad opened!")
# #         else:
# #             close_app('notepad')
    
# #     elif count == 2:
# #         # *** NEW: CLOSE ANY ACTIVE WINDOW (Notepad/PDF/Explorer/Browser/etc) ***
# #         pyautogui.hotkey('alt', 'f4')  # Universal close
# #         time.sleep(0.3)
# #         # Reset all app states
# #         app_states['notepad'] = None
# #         app_states['chrome'] = False
# #         app_states['explorer'] = None
# #         print("❌ ALL WINDOWS CLOSED!")
    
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


# # # def toggle_app(count):
# # #     """Toggle open/close"""
# # #     if count == 1:
# # #         if app_states['notepad'] is None or app_states['notepad'].poll() is not None:
# # #             app_states['notepad'] = subprocess.Popen(
# # #                 ["notepad.exe"] if platform.system() == "Windows" else ["gedit"]
# # #             )
# # #             print("🖊️ Notepad opened!")
# # #         else:
# # #             close_app('notepad')
    
# # #     elif count == 2:
# # #         if not app_states['chrome']:
# # #             webbrowser.open("https://google.com")
# # #             app_states['chrome'] = True
# # #             time.sleep(0.5)
# # #             print("🌐 Chrome opened!")
# # #         else:
# # #             close_app('chrome')
    
# # #     elif count == 3:
# # #         if app_states['explorer'] is None:
# # #             if platform.system() == "Windows":
# # #                 app_states['explorer'] = subprocess.Popen(["explorer.exe", "."])
# # #             else:
# # #                 app_states['explorer'] = subprocess.Popen(["xdg-open", "."])
# # #             time.sleep(0.5)
# # #             print("📁 Explorer opened!")
# # #         else:
# # #             close_app('explorer')

# # def process_gestures(img, lmList, detector):
# #     global hold_start, hold_count_sent, last_count_sent, gesture_mode, gesture_toggle_ready
# #     global scroll_mode, last_action_time, action_cooldown

# #     current_time = time.time()

# #     # Gesture mode toggle
# #     if keyboard.is_pressed('g') and gesture_toggle_ready:
# #         gesture_mode = not gesture_mode
# #         gesture_toggle_ready = False
# #         print(f"🎯 GESTURE MODE: {'ON' if gesture_mode else 'OFF'}")
# #     elif not keyboard.is_pressed('g'):
# #         gesture_toggle_ready = True

# #     # Scroll mode selection - OPTIMIZED SPEEDS
# #     if keyboard.is_pressed('1'):
# #         scroll_mode = 'slow'
# #         print("🐌 SCROLL MODE: SLOW (5)")
# #         time.sleep(0.3)
# #     if keyboard.is_pressed('2'):
# #         scroll_mode = 'medium'
# #         print("⚡ SCROLL MODE: MEDIUM (15)")
# #         time.sleep(0.3)
# #     if keyboard.is_pressed('3'):
# #         scroll_mode = 'fast'
# #         print("🚀 SCROLL MODE: ULTRA FAST (50)")
# #         time.sleep(0.3)

# #     # Finger detection
# #     if len(lmList) == 0:
# #         fingers = [0, 0, 0, 0, 0]
# #         count = 0
# #         # Reset when no hand detected
# #         hold_start = None
# #         hold_count_sent = None
# #     else:
# #         fingers = detector.fingersUp()
# #         count = sum(1 for f in fingers if f == 1)

# #     # *** OPTIMIZED SCROLLING WITH BETTER SPEEDS ***
# #     scroll_amounts = {'slow':  10, 'medium': 35, 'fast':  100}  # Much better speeds!
# #     scroll_amount = scroll_amounts[scroll_mode]
    
# #     if count == 4 and current_time - last_action_time > 0.2:  # Faster cooldown
# #         cv2.putText(img, f'↑ SCROLL {scroll_mode.upper()} x{scroll_amount}', (10, 180),
# #                     cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
# #         pyautogui.scroll(scroll_amount)
# #         last_action_time = current_time

# #     elif count == 5 and current_time - last_action_time > 0.2:  # Faster cooldown
# #         cv2.putText(img, f'↓ SCROLL {scroll_mode.upper()} x{scroll_amount}', (10, 180),
# #                     cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
# #         pyautogui.scroll(-scroll_amount)
# #         last_action_time = current_time

# #     # App toggle with hold gesture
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
                    
# #                 cv2.putText(img, f'HOLD {count}F ({elapsed:.1f}s)', (10, 210),
# #                             cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
# #     else:
# #         if count not in [1, 2, 3]:
# #             hold_start = None
# #             hold_count_sent = None

# #     return img, count, fingers, gesture_mode, scroll_mode

# # def run_painter_loop():
# #     global recognized_text, canvas_history

# #     # Colors
# #     WHITE = (255, 255, 255)
# #     BLACK = (0, 0, 0)
# #     RED = (0, 0, 255)
# #     BLUE = (255, 0, 0)
# #     YELLOW = (0, 255, 255)
# #     GREEN = (0, 255, 0)
# #     drawColor = RED
    
# #     # Initialize camera
# #     cap = cv2.VideoCapture(0)
# #     cap.set(3, 1280)
# #     cap.set(4, 720)
    
# #     # Get frame dimensions
# #     ret, frame = cap.read()
# #     height, width = frame.shape[:2] if ret else (720, 1280)
    
# #     # Initialize canvas and display
# #     imgCanvas = np.zeros((height, width, 3), np.uint8)
# #     pygame.init()
# #     DISPLAYSURF = pygame.display.set_mode((width, height), flags=pygame.HIDDEN)
    
# #     # Hand detector
# #     detector = htm.handDetector(detectionCon=0.65, trackCon=0.5)
    
# #     # Drawing variables
# #     xp, yp = 0, 0
# #     brushThickness = 25
# #     smoothing_factor = 0.7
# #     prev_x, prev_y = 0, 0
    
# #     # App state
# #     recognition_mode = "alphabet"
# #     drawing_coords = []
# #     is_drawing = False

# #     print("🚀 AIR WRITING + GESTURE CONTROL Started!")
# #     print("🎯 G=Toggle Gestures, 1/2/3=Scroll Speed")
# #     print("📝 A=Alphabet, N=Number, W=Word, SHIFT=Recognize")

# #     while True:
# #         success, img = cap.read()
# #         if not success:
# #             continue
            
# #         img = cv2.flip(img, 1)
# #         img = detector.findHands(img)
# #         lmList = detector.findPosition(img, draw=False)

# #         # *** PROCESS GESTURES FIRST ***
# #         img, finger_count, fingers, gesture_mode, scroll_mode = process_gestures(img, lmList, detector)

# #         # *** EFFICIENT UI ***
# #         # Left panel - Controls
# #         cv2.rectangle(img, (10, 10), (400, 200), (40, 40, 40), -1)
# #         cv2.putText(img, 'AIR WRITING + GESTURES', (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
# #         cv2.putText(img, f'Mode: {recognition_mode.upper()}', (20, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.6, GREEN, 2)
# #         cv2.putText(img, f'Fingers: {finger_count} {fingers}', (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
# #         cv2.putText(img, f'Gestures: {"ON" if gesture_mode else "OFF"}', (20, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,0) if gesture_mode else (0,0,255), 2)
# #         cv2.putText(img, f'Scroll: {scroll_mode.upper()}', (20, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,0), 2)
# #         cv2.putText(img, f'Undo: {len(canvas_history)}', (20, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
# #         cv2.putText(img, 'Index UP=Draw | DOWN=Move', (20, 170), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        
# #         # *** TEXT BOX - Right panel ***
# #         text_display = recognized_text[-40:] if len(recognized_text) > 40 else recognized_text
# #         cv2.rectangle(img, (width-450, 10), (width-10, 120), (40, 40, 40), -1)
# #         cv2.rectangle(img, (width-450, 10), (width-10, 120), (0, 255, 0), 2)
# #         cv2.putText(img, 'RECOGNIZED TEXT:', (width-440, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
# #         cv2.putText(img, f'{text_display}', (width-440, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
# #         cv2.putText(img, f'Chars: {len(recognized_text)}', (width-440, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

# #         # Bottom instructions
# #         cv2.rectangle(img, (10, height-80), (width-10, height-10), (40, 40, 40), -1)
# #         cv2.putText(img, "A=Alphabet | N=Number | W=Word | SHIFT=Recognize | CTRL=Undo | 5=Clear", 
# #                    (20, height-55), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
# #         cv2.putText(img, "G=Gestures | 1=SlowScroll | 2=MediumScroll | 3=FastScroll | SPACE=Space | BACKSPACE=Del", 
# #                    (20, height-30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)

# #         # *** PAINTING LOGIC (only if not in gesture mode or not using gesture fingers) ***
# #         current_x, current_y = 0, 0
# #         should_draw = False
        
# #         if len(lmList) > 0 and not (gesture_mode and finger_count in [1, 2, 3, 4, 5]):
# #             x1, y1 = lmList[8][1], lmList[8][2]  # Index finger tip
            
# #             # Smooth coordinates
# #             if prev_x == 0 and prev_y == 0:
# #                 prev_x, prev_y = x1, y1
            
# #             current_x = int(prev_x * smoothing_factor + x1 * (1 - smoothing_factor))
# #             current_y = int(prev_y * smoothing_factor + y1 * (1 - smoothing_factor))
# #             prev_x, prev_y = current_x, current_y
            
# #             # Simple drawing logic
# #             if fingers[1] == 1:  # Index finger up = draw
# #                 should_draw = True
# #                 # Drawing pointer (red)
# #                 cv2.circle(img, (current_x, current_y), 20, (0, 0, 255), 2)
# #                 cv2.circle(img, (current_x, current_y), 8, (0, 0, 255), cv2.FILLED)
# #             else:
# #                 # Moving pointer (green)
# #                 cv2.circle(img, (current_x, current_y), 15, (0, 255, 0), 2)
# #                 cv2.circle(img, (current_x, current_y), 5, (0, 255, 0), cv2.FILLED)
# #         else:
# #             prev_x, prev_y = 0, 0

# #         # *** DRAWING EXECUTION ***
# #         if should_draw:
# #             drawing_coords.append((current_x, current_y))
            
# #             if not is_drawing:
# #                 is_drawing = True
# #                 if drawing_coords:
# #                     canvas_history.append(imgCanvas.copy())
# #                     if len(canvas_history) > 15:
# #                         canvas_history.pop(0)
            
# #             if xp == 0 and yp == 0:
# #                 xp, yp = current_x, current_y
            
# #             # Draw only if moved significantly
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

# #         # *** KEYBOARD CONTROLS FOR PAINTING ***
# #         key_actions = {
# #             'a': lambda: ("alphabet", "✅ Mode: ALPHABET"),
# #             'n': lambda: ("number", "✅ Mode: NUMBER"), 
# #             'w': lambda: ("word", "✅ Mode: WORD"),
# #             'r': lambda: (RED, "🔴 Red color"),
# #             'y': lambda: (YELLOW, "🟡 Yellow color"),
# #             'g': lambda: (GREEN, "🟢 Green color"),
# #             'b': lambda: (BLUE, "🔵 Blue color")
# #         }
        
# #         for key, action in key_actions.items():
# #             if keyboard.is_pressed(key) and key != 'g':  # 'g' handled in gestures
# #                 result = action()
# #                 if key in ['a', 'n', 'w']:
# #                     recognition_mode = result[0]
# #                 else:
# #                     drawColor = result[0]
# #                 print(result[1])
# #                 time.sleep(0.2)
# #                 break

# #         # Special keys
# #         if keyboard.is_pressed('ctrl'):
# #             if canvas_history:
# #                 imgCanvas = canvas_history.pop().copy()
# #                 pygame.draw.rect(DISPLAYSURF, BLACK, (0, 0, width, height))
# #                 # Fast redraw
# #                 gray = cv2.cvtColor(imgCanvas, cv2.COLOR_BGR2GRAY)
# #                 contours, _ = cv2.findContours(gray, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
# #                 for contour in contours:
# #                     for point in contour:
# #                         x, y = point[0]
# #                         pygame.draw.circle(DISPLAYSURF, WHITE, (x, y), 2)
# #                 print("↩️ Undo")
# #             time.sleep(0.3)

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

# #         if keyboard.is_pressed('shift'):
# #             if len(drawing_coords) > 8:
# #                 print(f"🤖 Recognizing ({recognition_mode})...")
                
# #                 # Efficient bounding box calculation
# #                 x_coords = [p[0] for p in drawing_coords]
# #                 y_coords = [p[1] for p in drawing_coords]
                
# #                 rect_min_x = max(min(x_coords) - 15, 0)
# #                 rect_max_x = min(max(x_coords) + 15, width)
# #                 rect_min_y = max(min(y_coords) - 15, 0)
# #                 rect_max_y = min(max(y_coords) + 15, height)

# #                 drawn_char = imgCanvas[rect_min_y:rect_max_y, rect_min_x:rect_max_x]
                
# #                 if drawn_char.size > 0:
# #                     result = recognize_with_gemini(drawn_char, recognition_mode)
                    
# #                     if result != "?":
# #                         recognized_text += result
# #                         print(f"✅ Recognized: '{result}'")
# #                         type_to_notepad(result)
# #                     else:
# #                         print("❌ Unclear - try again")
                
# #                 # Save and reset
# #                 canvas_history.append(imgCanvas.copy())
# #                 imgCanvas = np.zeros((height, width, 3), np.uint8)
# #                 pygame.draw.rect(DISPLAYSURF, BLACK, (0, 0, width, height))
# #                 drawing_coords = []
# #                 xp, yp = 0, 0
# #                 is_drawing = False
# #             else:
# #                 print("⚠️ Draw something first!")
# #             time.sleep(0.5)

# #         if keyboard.is_pressed('space'): 
# #             recognized_text += " "
# #             pyautogui.press('space')
# #             print("⌨️ Space added")
# #             time.sleep(0.3)

# #         if keyboard.is_pressed('backspace'): 
# #             if recognized_text:
# #                 recognized_text = recognized_text[:-1]
# #                 pyautogui.press('backspace')
# #                 print("⌨️ Deleted character")
# #             time.sleep(0.3)

# #         # *** CANVAS OVERLAY ***
# #         imgGray = cv2.cvtColor(imgCanvas, cv2.COLOR_BGR2GRAY)
# #         _, imgInv = cv2.threshold(imgGray, 50, 255, cv2.THRESH_BINARY_INV)
# #         imgInv = cv2.cvtColor(imgInv, cv2.COLOR_GRAY2BGR)
# #         img = cv2.bitwise_and(img, imgInv)
# #         img = cv2.bitwise_or(img, imgCanvas)

# #         pygame.display.update()
# #         yield img, lmList, cap, detector

# import cv2
# import numpy as np
# import HandTrackingModule as htm
# import keyboard
# import pygame
# import time
# import google.generativeai as genai
# from PIL import Image
# import pyautogui
# import platform
# import subprocess

# # ==================== GLOBAL STATE ====================
# recognized_text = ""
# canvas_history = []

# # Gesture control state
# hold_start = None
# hold_count_sent = None
# last_count_sent = None
# gesture_mode = False
# gesture_toggle_ready = True
# scroll_mode = 'medium'
# last_action_time = 0
# action_cooldown = 1.5

# # Application state for controlling apps
# app_states = {
#     'notepad': None,
#     'explorer': None
# }

# # ==================== GEMINI CONFIG ====================
# GEMINI_API_KEY = "AIzaSyDqX1f-rpLOBRLbWKlw-s3VQ7sPEenlKCw"
# genai.configure(api_key=GEMINI_API_KEY)
# model_gemini = genai.GenerativeModel('models/gemini-2.5-flash')
# last_request_time = 0
# MIN_REQUEST_INTERVAL = 4

# # ========== HANDWRITING RECOGNITION ==========
# def recognize_with_gemini(image_array, recognition_mode="alphabet"):
#     global last_request_time
#     try:
#         time_since_last = time.time() - last_request_time
#         if time_since_last < MIN_REQUEST_INTERVAL:
#             time.sleep(MIN_REQUEST_INTERVAL - time_since_last)
#         pil_img = Image.fromarray(cv2.cvtColor(image_array, cv2.COLOR_BGR2RGB))
#         if recognition_mode == "alphabet":
#             prompt = "Look at this handwritten character. Reply with ONLY one letter (a-z). Just the single letter, nothing else."
#         elif recognition_mode == "number":
#             prompt = "Look at this handwritten number. Reply with ONLY the full number (can be multiple digits). Just the number, nothing else."
#         elif recognition_mode == "word":
#             prompt = "Look at this handwritten word. Reply with ONLY the complete word you see. Just the word, nothing else."
#         else:
#             prompt = "Look at this handwritten text. Reply with what you see."
#         response = model_gemini.generate_content([prompt, pil_img])
#         last_request_time = time.time()
#         result = response.text.strip().lower()
#         return result if result else "?"
#     except Exception as e:
#         print(f"❌ Gemini Error: {str(e)}")
#         return "?"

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

# def toggle_app(count):
#     """
#     1 finger: toggle Notepad
#     2 fingers: universal close active window
#     3 fingers: toggle Explorer
#     """
#     if count == 1:
#         if app_states['notepad'] is None or app_states['notepad'].poll() is not None:
#             app_states['notepad'] = subprocess.Popen(
#                 ["notepad.exe"] if platform.system() == "Windows" else ["gedit"]
#             )
#             print("🖊️ Notepad opened!")
#         else:
#             close_app('notepad')
#     elif count == 2:
#         pyautogui.hotkey('alt', 'f4')  # Universal close
#         time.sleep(0.3)
#         app_states['notepad'] = None
#         app_states['explorer'] = None
#         print("❌ ALL WINDOWS CLOSED!")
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

# # ========== GESTURE PROCESSING ==========
# def process_gestures(img, lmList, detector):
#     global hold_start, hold_count_sent, last_count_sent, gesture_mode, gesture_toggle_ready
#     global scroll_mode, last_action_time, action_cooldown

#     current_time = time.time()

#     # Gesture mode toggle
#     if keyboard.is_pressed('g') and gesture_toggle_ready:
#         gesture_mode = not gesture_mode
#         gesture_toggle_ready = False
#         print(f"🎯 GESTURE MODE: {'ON' if gesture_mode else 'OFF'}")
#     elif not keyboard.is_pressed('g'):
#         gesture_toggle_ready = True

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

#     # Finger detection
#     if len(lmList) == 0:
#         fingers = [0, 0, 0, 0, 0]
#         count = 0
#         hold_start = None
#         hold_count_sent = None
#     else:
#         fingers = detector.fingersUp()
#         count = sum(1 for f in fingers if f == 1)

#     # Scrolling
#     scroll_amounts = {'slow': 10, 'medium': 35, 'fast': 100}
#     scroll_amount = scroll_amounts[scroll_mode]
#     if count == 4 and current_time - last_action_time > 0.2:
#         cv2.putText(img, f'↑ SCROLL {scroll_mode.upper()} x{scroll_amount}', (10, 180),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
#         pyautogui.scroll(scroll_amount)
#         last_action_time = current_time
#     elif count == 5 and current_time - last_action_time > 0.2:
#         cv2.putText(img, f'↓ SCROLL {scroll_mode.upper()} x{scroll_amount}', (10, 180),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
#         pyautogui.scroll(-scroll_amount)
#         last_action_time = current_time

#     # App toggles with hold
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

#                 cv2.putText(img, f'HOLD {count}F ({elapsed:.1f}s)', (10, 210),
#                             cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
#     else:
#         if count not in [1, 2, 3]:
#             hold_start = None
#             hold_count_sent = None

#     return img, count, fingers, gesture_mode, scroll_mode

# # ========== VIRTUAL PAINTER LOOP ==========
# def run_painter_loop():
#     global recognized_text, canvas_history

#     # Colors
#     WHITE = (255, 255, 255)
#     BLACK = (0, 0, 0)
#     RED = (0, 0, 255)
#     BLUE = (255, 0, 0)
#     YELLOW = (0, 255, 255)
#     GREEN = (0, 255, 0)
#     drawColor = RED

#     cap = cv2.VideoCapture(0)
#     cap.set(3, 1280)
#     cap.set(4, 720)
#     ret, frame = cap.read()
#     height, width = frame.shape[:2] if ret else (720, 1280)
#     imgCanvas = np.zeros((height, width, 3), np.uint8)
#     pygame.init()
#     DISPLAYSURF = pygame.display.set_mode((width, height), flags=pygame.HIDDEN)
#     detector = htm.handDetector(detectionCon=0.65, trackCon=0.5)
#     xp, yp = 0, 0
#     smoothing_factor = 0.7
#     prev_x, prev_y = 0, 0
#     recognition_mode = "alphabet"
#     drawing_coords = []
#     is_drawing = False

#     print("🚀 AIR WRITING + GESTURE CONTROL Started!")
#     print("🎯 G=Toggle Gestures, 1/2/3=Scroll Speed")
#     print("📝 A=Alphabet, N=Number, W=Word, SHIFT=Recognize")

#     while True:
#         success, img = cap.read()
#         if not success:
#             continue
#         img = cv2.flip(img, 1)
#         img = detector.findHands(img)
#         lmList = detector.findPosition(img, draw=False)

#         img, finger_count, fingers, gesture_mode, scroll_mode = process_gestures(img, lmList, detector)

#         # Left panel UI
#         cv2.rectangle(img, (10, 10), (400, 200), (40, 40, 40), -1)
#         cv2.putText(img, 'AIR WRITING + GESTURES', (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
#         cv2.putText(img, f'Mode: {recognition_mode.upper()}', (20, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.6, GREEN, 2)
#         cv2.putText(img, f'Fingers: {finger_count} {fingers}', (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
#         cv2.putText(img, f'Gestures: {"ON" if gesture_mode else "OFF"}', (20, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,0) if gesture_mode else (0,0,255), 2)
#         cv2.putText(img, f'Scroll: {scroll_mode.upper()}', (20, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,0), 2)
#         cv2.putText(img, f'Undo: {len(canvas_history)}', (20, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
#         cv2.putText(img, 'Index UP=Draw | DOWN=Move', (20, 170), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

#         # Text Box - Right panel
#         text_display = recognized_text[-40:] if len(recognized_text) > 40 else recognized_text
#         cv2.rectangle(img, (width-450, 10), (width-10, 120), (40, 40, 40), -1)
#         cv2.rectangle(img, (width-450, 10), (width-10, 120), (0, 255, 0), 2)
#         cv2.putText(img, 'RECOGNIZED TEXT:', (width-440, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
#         cv2.putText(img, f'{text_display}', (width-440, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
#         cv2.putText(img, f'Chars: {len(recognized_text)}', (width-440, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

#         # Instructions - Bottom
#         cv2.rectangle(img, (10, height-80), (width-10, height-10), (40, 40, 40), -1)
#         cv2.putText(img, "A=Alphabet | N=Number | W=Word | SHIFT=Recognize | CTRL=Undo | 5=Clear", 
#                     (20, height-55), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
#         cv2.putText(img, "G=Gestures | 1=SlowScroll | 2=MediumScroll | 3=FastScroll | SPACE=Space | BACKSPACE=Del", 
#                     (20, height-30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)

#         # Drawing logic
#         current_x, current_y = 0, 0
#         should_draw = False
        
#         if len(lmList) > 0 and not (gesture_mode and finger_count in [1, 2, 3, 4, 5]):
#             x1, y1 = lmList[8][1], lmList[8][2]
#             if prev_x == 0 and prev_y == 0:
#                 prev_x, prev_y = x1, y1
#             current_x = int(prev_x * smoothing_factor + x1 * (1 - smoothing_factor))
#             current_y = int(prev_y * smoothing_factor + y1 * (1 - smoothing_factor))
#             prev_x, prev_y = current_x, current_y
#             if fingers[1] == 1:
#                 should_draw = True
#                 cv2.circle(img, (current_x, current_y), 20, (0, 0, 255), 2)
#                 cv2.circle(img, (current_x, current_y), 8, (0, 0, 255), cv2.FILLED)
#             else:
#                 cv2.circle(img, (current_x, current_y), 15, (0, 255, 0), 2)
#                 cv2.circle(img, (current_x, current_y), 5, (0, 255, 0), cv2.FILLED)
#         else:
#             prev_x, prev_y = 0, 0

#         # Drawing execution
#         if should_draw:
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
#                 cv2.line(img, (xp, yp), (current_x, current_y), drawColor, 25)
#                 cv2.line(imgCanvas, (xp, yp), (current_x, current_y), drawColor, 25)
#                 pygame.draw.line(DISPLAYSURF, WHITE, (xp, yp), (current_x, current_y), 25)
#             xp, yp = current_x, current_y
#         else:
#             if is_drawing:
#                 is_drawing = False
#             xp, yp = 0, 0

#         # Keyboard controls (drawing and mode)
#         key_actions = {
#             'a': lambda: ("alphabet", "✅ Mode: ALPHABET"),
#             'n': lambda: ("number", "✅ Mode: NUMBER"), 
#             'w': lambda: ("word", "✅ Mode: WORD"),
#             'r': lambda: (RED, "🔴 Red color"),
#             'y': lambda: (YELLOW, "🟡 Yellow color"),
#             'g': lambda: (GREEN, "🟢 Green color"),
#             'b': lambda: (BLUE, "🔵 Blue color")
#         }
#         for key, action in key_actions.items():
#             if keyboard.is_pressed(key) and key != 'g':
#                 result = action()
#                 if key in ['a', 'n', 'w']:
#                     recognition_mode = result[0]
#                 else:
#                     drawColor = result[0]
#                 print(result[1])
#                 time.sleep(0.2)
#                 break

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

#         # Recognition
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
#                 canvas_history.append(imgCanvas.copy())
#                 imgCanvas = np.zeros((height, width, 3), np.uint8)
#                 pygame.draw.rect(DISPLAYSURF, BLACK, (0, 0, width, height))
#                 drawing_coords = []
#                 xp, yp = 0, 0
#                 is_drawing = False
#             else:
#                 print("⚠️ Draw something first!")
#             time.sleep(0.5)

#         # Space key
#         if keyboard.is_pressed('space'):
#             recognized_text += " "
#             pyautogui.press('space')
#             print("⌨️ Space added")
#             time.sleep(0.3)

#         # Backspace key
#         if keyboard.is_pressed('backspace'):
#             if recognized_text:
#                 recognized_text = recognized_text[:-1]
#                 pyautogui.press('backspace')
#                 print("⌨️ Deleted character")
#             time.sleep(0.3)

#         # Canvas overlay
#         imgGray = cv2.cvtColor(imgCanvas, cv2.COLOR_BGR2GRAY)
#         _, imgInv = cv2.threshold(imgGray, 50, 255, cv2.THRESH_BINARY_INV)
#         imgInv = cv2.cvtColor(imgInv, cv2.COLOR_GRAY2BGR)
#         img = cv2.bitwise_and(img, imgInv)
#         img = cv2.bitwise_or(img, imgCanvas)

#         pygame.display.update()
#         yield img, lmList, cap, detector

# # ========== RUN APP ==========
# def main():
#     painter = run_painter_loop()
#     for img, lmList, cap, detector in painter:
#         if img is not None and len(img.shape) == 3 and img.shape[2] == 3:
#             cv2.imshow("Virtual Painter + Gestures", img)
#         else:
#             print("⚠️ Invalid image for display")
#             continue
#         if cv2.waitKey(1) & 0xFF == 27:  # ESC
#             cap.release()
#             cv2.destroyAllWindows()
#             break

# if __name__ == "__main__":
#     main()


















