# import cv2
# import time
# import threading
# import platform
# import subprocess
# import webbrowser
# import pyautogui
# import keyboard

# # Global state
# hold_start = None
# hold_count_sent = None
# gesture_mode = False
# gesture_toggle_ready = True  # for proper debounce
# scroll_mode = 'slow'
# last_action_time = 0
# action_cooldown = 1.0  # 1 second cooldown between actions

# # Track open apps
# app_states = {
#     'notepad': None,
#     'explorer': None
# }

# def close_app(app_name):
#     """Close specific app (notepad/explorer only)"""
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
#     """2 fingers = CLOSE ANY ACTIVE WINDOW | 1 finger = Notepad toggle | 3 finger = Explorer toggle"""
#     if count == 1:
#         if app_states['notepad'] is None or app_states['notepad'].poll() is not None:
#             app_states['notepad'] = subprocess.Popen(
#                 ["notepad.exe"] if platform.system() == "Windows" else ["gedit"]
#             )
#             print("🖊️ Notepad opened!")
#         else:
#             close_app('notepad')
#     elif count == 2:
#         # Universal close-any-window action
#         pyautogui.hotkey('alt', 'f4')  # Closes active window
#         time.sleep(0.3)
#         # Reset all app states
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

# def process_gestures(img, lmList, detector):
#     global hold_start, hold_count_sent, gesture_mode, gesture_toggle_ready
#     global scroll_mode, last_action_time, action_cooldown

#     current_time = time.time()

#     # Gesture mode toggle (debounced)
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

#     # Scroll amounts
#     scroll_amounts = {'slow': 10, 'medium': 35, 'fast': 100}
#     scroll_amount = scroll_amounts[scroll_mode]

#     # Scrolling gestures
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

#     # App toggle gestures on hold
#     if gesture_mode and count in [1, 2, 3]:
#         if hold_start is None:
#             hold_start = current_time
#             hold_count_sent = None
#         else:
#             elapsed = current_time - hold_start
#             if elapsed >= 0.8 and hold_count_sent != count:
#                 toggle_app(count)
#                 hold_count_sent = count
#                 last_action_time = current_time
#                 hold_start = None
#             cv2.putText(img, f'HOLD {count}F ({elapsed:.1f}s)', (10, 210),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
#     else:
#         if count not in [1, 2, 3]:
#             hold_start = None
#             hold_count_sent = None

#     return img, count, fingers, gesture_mode, scroll_mode




# import cv2
# import time
# import threading
# import platform
# import subprocess
# import webbrowser
# import pyautogui
# import keyboard

# # Global state
# hold_start = None
# hold_count_sent = None
# gesture_mode = False
# gesture_toggle_ready = True  # for proper debounce
# scroll_mode = 'slow'
# last_action_time = 0
# action_cooldown = 1.0  # 1 second between actions

# def process_gestures(img, lmList, detector):
#     global hold_start, hold_count_sent, gesture_mode, gesture_toggle_ready
#     global scroll_mode, last_action_time, action_cooldown

#     current_time = time.time()

#     # --- Robust gesture toggle (debounced) ---
#     if keyboard.is_pressed('g') and gesture_toggle_ready:
#         gesture_mode = not gesture_mode
#         gesture_toggle_ready = False
       
#     elif not keyboard.is_pressed('g'):
#         gesture_toggle_ready = True

#     # SCROLL MODE (debounced)
#     if keyboard.is_pressed('s'):
#         scroll_mode = 'slow'
        
#     if keyboard.is_pressed('m'):
#         scroll_mode = 'medium'
        
#     if keyboard.is_pressed('f'):
#         scroll_mode = 'fast'
      

#     # Finger detection
#     if len(lmList) == 0:
#         fingers = [0, 0, 0, 0, 0]
#         count = 0
#     else:
#         fingers = detector.fingersUp()  # Your detector, works reliably
#         count = sum(1 for f in fingers if f == 1)

#     # Scrolling (always possible)
#     scroll_amount = {'slow': 8, 'medium': 18, 'fast': 38}[scroll_mode]
#     if count == 4 and current_time - last_action_time > action_cooldown:
#         cv2.putText(img, f'↑ SCROLL {scroll_mode.upper()} x{scroll_amount}', (10, 80),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
#         pyautogui.scroll(scroll_amount)
#         last_action_time = current_time

#     elif count == 5 and current_time - last_action_time > action_cooldown:
#         cv2.putText(img, f'↓ SCROLL {scroll_mode.upper()} x{scroll_amount}', (10, 80),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
#         pyautogui.scroll(-scroll_amount)
#         last_action_time = current_time

#     # Gesture apps: only if in gesture mode and after cooldown + hold
#     if gesture_mode and count in [1, 2, 3] and current_time - last_action_time > action_cooldown:
#         if hold_start is None:
#             hold_start = current_time
#         else:
#             elapsed = current_time - hold_start
#             if elapsed >= 0.8 and hold_count_sent != count:
#                 if count == 1:
#                     subprocess.Popen(["notepad.exe"] if platform.system() == "Windows" else ["gedit"])
                   
#                 elif count == 2:
#                     webbrowser.open("https://google.com")
                     
#                 elif count == 3:
#                     subprocess.Popen(["explorer.exe"] if platform.system() == "Windows" else ["xdg-open", "."])
                   
#                 hold_count_sent = count
#                 last_action_time = current_time
#             cv2.putText(img, f'HOLD {count}F ({elapsed:.1f}s)', (10, 120),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
#     else:
#         hold_start = None
#         hold_count_sent = None

#     return img

