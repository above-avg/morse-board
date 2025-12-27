import time
import threading
from pynput import keyboard
import tkinter as tk

DOT_THRESHOLD = 0.25
LETTER_GAP = 0.6
WORD_GAP = 1.2
POST_RELEASE_LOCK = 0.2

BG = "#000000"
FG = "#FFFFFF"
MORSE_COLOR = "#00FFFF"
BTN_BG = "#222222"
BTN_FG = "#FFFFFF"

MORSE_DICT = {
    ".-": "A", "-.": "N",
    "-...": "B", "-.-.": "C", "-..": "D",
    ".": "E", "..-.": "F", "--.": "G", "....": "H",
    "..": "I", ".---": "J", "-.-": "K", ".-..": "L",
    "--": "M", "---": "O", ".--.": "P",
    "--.-": "Q", ".-.": "R", "...": "S", "-": "T",
    "..-": "U", "...-": "V", ".--": "W", "-..-": "X",
    "-.--": "Y", "--..": "Z"
}

press_time = None
last_release = 0
last_activity = 0
current_symbol = ""
decoded_text = ""

# ---------------- UI HELPERS ----------------
def update_ui():
    morse_label.config(text=current_symbol)
    text_label.config(text=decoded_text)

def decode_symbol():
    global current_symbol, decoded_text
    if current_symbol:
        decoded_text += MORSE_DICT.get(current_symbol, "?")
        current_symbol = ""
        update_ui()

def clear_all():
    global press_time, last_release, last_activity
    global current_symbol, decoded_text
    press_time = None
    last_release = 0
    last_activity = 0
    current_symbol = ""
    decoded_text = ""
    update_ui()

# ---------------- INPUT ----------------
def on_press(key):
    global press_time, last_activity
    if key == keyboard.Key.space and press_time is None:
        press_time = time.time()
        last_activity = time.time()

def on_release(key):
    global press_time, current_symbol, last_release, last_activity
    if key == keyboard.Key.space and press_time is not None:
        duration = time.time() - press_time
        current_symbol += "." if duration < DOT_THRESHOLD else "-"
        press_time = None
        last_release = time.time()
        last_activity = time.time()
        update_ui()

# ---------------- GAP MONITOR ----------------
def gap_monitor():
    global decoded_text
    while True:
        now = time.time()

        if press_time is not None:
            time.sleep(0.05)
            continue

        if now - last_activity < POST_RELEASE_LOCK:
            time.sleep(0.05)
            continue

        gap = now - last_release

        if current_symbol:
            if gap >= WORD_GAP:
                decode_symbol()
                decoded_text += " "
                update_ui()
            elif gap >= LETTER_GAP:
                decode_symbol()

        time.sleep(0.05)

# ---------------- WINDOW ----------------
root = tk.Tk()
root.title("Morse Code to Text")
root.configure(bg=BG)

tk.Label(root, text="Hold SPACE for Morse input",
         font=("Arial", 14),
         bg=BG, fg=FG).pack(pady=5)

morse_label = tk.Label(root, text="",
                       font=("Courier", 20),
                       bg=BG, fg=MORSE_COLOR)
morse_label.pack(pady=5)

text_label = tk.Label(root, text="",
                      font=("Arial", 18),
                      bg=BG, fg=FG,
                      wraplength=600, justify="center")
text_label.pack(pady=10)

tk.Button(root, text="Clear",
          font=("Arial", 12),
          bg=BTN_BG, fg=BTN_FG,
          activebackground="#333333",
          activeforeground=BTN_FG,
          relief="flat",
          command=clear_all).pack(pady=5)

listener = keyboard.Listener(on_press=on_press, on_release=on_release)
listener.start()

threading.Thread(target=gap_monitor, daemon=True).start()

root.mainloop()
