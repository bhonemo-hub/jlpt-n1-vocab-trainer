import json
import random
import tkinter as tk
from tkinter import messagebox
import ctypes

# ---------- Built-in Windows Text-to-Speech ----------
def speak(text):
    try:
        sapi = ctypes.windll.sapi.SpVoice
        sapi.Speak(text)
    except:
        pass

# ---------- Load Data ----------
with open("vocab_n1.json", "r", encoding="utf-8") as f:
    vocab = json.load(f)

try:
    with open("progress.json", "r", encoding="utf-8") as f:
        progress = json.load(f)
except:
    progress = {"total_attempts": 0, "correct_answers": 0, "history": []}

progress.setdefault("total_attempts", 0)
progress.setdefault("correct_answers", 0)
progress.setdefault("history", [])

# ---------- Helper Functions ----------
SESSION_SIZE = 10
session_count = 0
review_mode = False

def get_wrong_words():
    return [h["word"] for h in progress["history"] if h["result"] == "wrong"]

def choose_word():
    if review_mode:
        wrong = get_wrong_words()
        if wrong:
            return random.choice(wrong)

    words = [item["word"] for item in vocab]
    weights = []
    for item in vocab:
        w = item["word"]
        wrong_count = sum(1 for h in progress["history"] if h["word"] == w and h["result"] == "wrong")
        weights.append(1 + wrong_count * 2)

    return random.choices(words, weights=weights)[0]

def get_item(word):
    for item in vocab:
        if item["word"] == word:
            return item
    return None

def make_choices(correct_item):
    meanings = [v["meaning"] for v in vocab if v["word"] != correct_item["word"]]
    random.shuffle(meanings)
    options = meanings[:3] + [correct_item["meaning"]]
    random.shuffle(options)
    return options

# ---------- GUI Setup ----------
root = tk.Tk()
root.title("JLPT N1 Vocabulary Trainer (Advanced)")
root.geometry("620x480")
root.configure(bg="#121212")

FG = "#ffffff"
ACCENT = "#4fc3f7"
WRONG = "#ff5252"
RIGHT = "#69f0ae"
BTN_BG = "#333333"

current_word = choose_word()
current_item = get_item(current_word)
current_choices = []
selected_choice = tk.IntVar(value=-1)

# ---------- Widgets ----------
title_label = tk.Label(root, text="JLPT N1 Vocabulary Trainer",
                       font=("Segoe UI", 18, "bold"), fg=ACCENT, bg="#121212")
title_label.pack(pady=10)

word_label = tk.Label(root, text="", font=("Segoe UI", 28, "bold"),
                      fg=FG, bg="#121212")
word_label.pack(pady=5)

reading_label = tk.Label(root, text="", font=("Segoe UI", 18),
                         fg="#bbbbbb", bg="#121212")
reading_label.pack(pady=5)

choice_buttons = []
for i in range(4):
    btn = tk.Radiobutton(root, text="", variable=selected_choice, value=i,
                         font=("Segoe UI", 14),
                         indicatoron=False,
                         width=30,
                         bg=BTN_BG, fg=FG,
                         selectcolor=ACCENT,
                         activebackground="#444444",
                         activeforeground=FG)
    btn.pack(pady=3)
    choice_buttons.append(btn)

feedback_label = tk.Label(root, text="", font=("Segoe UI", 16),
                          fg=FG, bg="#121212")
feedback_label.pack(pady=10)

# Progress bar
progress_frame = tk.Frame(root, bg="#121212")
progress_frame.pack(pady=5)

progress_canvas = tk.Canvas(progress_frame, width=300, height=20,
                            bg="#222222", highlightthickness=0)
progress_canvas.pack(side=tk.LEFT, padx=5)

progress_text = tk.Label(progress_frame, text="", font=("Segoe UI", 12),
                         fg="#cccccc", bg="#121212")
progress_text.pack(side=tk.LEFT, padx=5)

# Buttons
btn_frame = tk.Frame(root, bg="#121212")
btn_frame.pack(pady=15)

check_button = tk.Button(btn_frame, text="Check Answer",
                         font=("Segoe UI", 14),
                         bg=ACCENT, fg="#000000",
                         padx=10, pady=5,
                         command=lambda: check_answer())
check_button.grid(row=0, column=0, padx=5)

next_button = tk.Button(btn_frame, text="Next Word",
                        font=("Segoe UI", 12),
                        bg="#444444", fg=FG,
                        padx=10, pady=5,
                        command=lambda: next_word(False))
next_button.grid(row=0, column=1, padx=5)

review_button = tk.Button(btn_frame, text="Review Mistakes",
                          font=("Segoe UI", 12),
                          bg="#ff9800", fg="#000000",
                          padx=10, pady=5,
                          command=lambda: next_word(True))
review_button.grid(row=0, column=2, padx=5)

tts_button = tk.Button(btn_frame, text="🔊 Speak Reading + Meaning",
                       font=("Segoe UI", 12),
                       bg="#66bb6a", fg="#000000",
                       padx=10, pady=5,
                       command=lambda: speak(current_item["reading"] + " " + current_item["meaning"]))
tts_button.grid(row=0, column=3, padx=5)

save_button = tk.Button(root, text="Save Progress",
                        font=("Segoe UI", 12),
                        bg="#66bb6a", fg="#000000",
                        padx=10, pady=5,
                        command=lambda: save_progress())
save_button.pack(pady=5)

# ---------- Functions ----------
def update_progress_bar():
    total = progress["total_attempts"]
    correct = progress["correct_answers"]
    percent = int((correct / total) * 100) if total > 0 else 0

    progress_canvas.delete("all")
    progress_canvas.create_rectangle(0, 0, 300, 20, fill="#222222", outline="")
    fill_width = int(300 * (percent / 100))
    progress_canvas.create_rectangle(0, 0, fill_width, 20, fill=ACCENT, outline="")
    progress_text.config(text=f"Accuracy: {percent}% ({correct}/{total})")

def update_display():
    global current_item, current_choices
    current_item = get_item(current_word)
    word_label.config(text=current_item["word"])
    reading_label.config(text=current_item["reading"])

    current_choices = make_choices(current_item)
    selected_choice.set(-1)

    for i, btn in enumerate(choice_buttons):
        btn.config(text=current_choices[i])

    feedback_label.config(text="")

def check_answer():
    global session_count

    idx = selected_choice.get()
    if idx == -1:
        messagebox.showinfo("Select", "Please choose an answer.")
        return

    user_choice = current_choices[idx]
    correct_meaning = current_item["meaning"]

    progress["total_attempts"] += 1
    session_count += 1

    if user_choice == correct_meaning:
        feedback_label.config(text="✔ Correct!", fg=RIGHT)
        progress["correct_answers"] += 1
        progress["history"].append({"word": current_item["word"], "result": "correct"})
    else:
        feedback_label.config(text=f"✘ Wrong. Correct: {correct_meaning}", fg=WRONG)
        progress["history"].append({"word": current_item["word"], "result": "wrong"})

    update_progress_bar()

    if session_count >= SESSION_SIZE:
        show_session_summary()
        session_count = 0

def next_word(use_review):
    global current_word, review_mode
    review_mode = use_review
    current_word = choose_word()
    update_display()

def save_progress():
    with open("progress.json", "w", encoding="utf-8") as f:
        json.dump(progress, f, ensure_ascii=False, indent=2)
    messagebox.showinfo("Saved", "Progress saved successfully!")

def show_session_summary():
    wrong_words = sorted(set(get_wrong_words()))
    msg = f"Session complete ({SESSION_SIZE} questions).\n\n"
    msg += f"Total attempts: {progress['total_attempts']}\n"
    msg += f"Correct answers: {progress['correct_answers']}\n\n"

    if wrong_words:
        msg += "Words to review:\n" + "\n".join(wrong_words)
    else:
        msg += "Great! No mistakes this session."

    messagebox.showinfo("Session Summary", msg)

# ---------- Init ----------
update_display()
update_progress_bar()

root.mainloop()