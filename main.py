
import tkinter as tk
import random
import time
import json
import os

sentences = [
    "Python is a powerful programming language.",
    "Practice makes a person perfect.",
    "Coding is fun and creative.",
    "Never stop learning new things.",
    "Technology makes life easier.",
    "Success comes from consistent practice.",
    "Programming improves problem solving skills."
]

class TypingTest:

    def __init__(self, root):
        self.root = root
        self.root.title("KeyBlitz - Typing Speed Tester")
        self.root.geometry("700x550")
        self.root.configure(bg="#1e1e2e")
        self.root.resizable(False, False)

        self.time_left = 60
        self.running = False
        self.finished = False
        self.start_time = None
        self.best_score = self.load_best()

        self.create_ui()
        self.new_sentence()

    def create_ui(self):

        tk.Label(
            self.root,
            text="⚡ KEYBLITZ",
            font=("Arial", 28, "bold"),
            bg="#1e1e2e",
            fg="#89b4fa"
        ).pack(pady=15)

        tk.Label(
            self.root,
            text="Improve your typing speed!",
            font=("Arial", 12),
            bg="#1e1e2e",
            fg="white"
        ).pack()

        self.timer_label = tk.Label(
            self.root,
            text="Time: 60s",
            font=("Arial", 20, "bold"),
            bg="#1e1e2e",
            fg="#f9e2af"
        )
        self.timer_label.pack(pady=15)

        self.sentence_label = tk.Label(
            self.root,
            text="",
            font=("Arial", 15),
            bg="#313244",
            fg="#cdd6f4",
            wraplength=580,
            padx=15,
            pady=20
        )
        self.sentence_label.pack(padx=30, fill="x")

        self.entry = tk.Text(
            self.root,
            height=5,
            width=65,
            font=("Arial", 12),
            bg="#45475a",
            fg="white",
            insertbackground="white",
            wrap="word"
        )
        self.entry.pack(pady=20)

        self.entry.bind("<KeyRelease>", self.update_stats)

        stats = tk.Frame(self.root, bg="#1e1e2e")
        stats.pack(pady=10)

        self.wpm_label = tk.Label(
            stats, text="WPM: 0",
            font=("Arial", 16, "bold"),
            bg="#1e1e2e", fg="#a6e3a1"
        )
        self.wpm_label.grid(row=0, column=0, padx=25)

        self.accuracy_label = tk.Label(
            stats, text="Accuracy: 100%",
            font=("Arial", 16, "bold"),
            bg="#1e1e2e", fg="#89b4fa"
        )
        self.accuracy_label.grid(row=0, column=1, padx=25)

        self.best_label = tk.Label(
            self.root,
            text=f"Best WPM: {self.best_score}",
            font=("Arial", 14),
            bg="#1e1e2e",
            fg="#f5c2e7"
        )
        self.best_label.pack(pady=10)

        buttons = tk.Frame(self.root, bg="#1e1e2e")
        buttons.pack(pady=10)

        tk.Button(
            buttons,
            text="Restart Test",
            command=self.restart,
            font=("Arial", 12, "bold"),
            bg="#89b4fa",
            fg="#11111b",
            padx=15
        ).grid(row=0, column=0, padx=10)

        tk.Button(
            buttons,
            text="Finish Test",
            command=self.finish,
            font=("Arial", 12, "bold"),
            bg="#a6e3a1",
            fg="#11111b",
            padx=15
        ).grid(row=0, column=1, padx=10)

        self.result_label = tk.Label(
            self.root,
            text="Start typing to begin!",
            font=("Arial", 13),
            bg="#1e1e2e",
            fg="white"
        )
        self.result_label.pack(pady=10)

    def new_sentence(self):
        self.sentence = random.choice(sentences)
        self.sentence_label.config(text=self.sentence)

    def start_test(self, event=None):
        if not self.running and not self.finished:
            self.running = True
            self.start_time = time.time()
            self.update_timer()

    def update_timer(self):
        if self.running and self.time_left > 0:
            self.timer_label.config(
                text=f"Time: {self.time_left}s"
            )
            self.time_left -= 1
            self.root.after(1000, self.update_timer)
        elif self.running:
            self.finish()

    def update_stats(self, event=None):

        if self.finished:
            return

        self.start_test()

        typed = self.entry.get("1.0", "end-1c")

        elapsed = max(1, time.time() - self.start_time)

        words = len(typed.split())
        wpm = round(words / (elapsed / 60))

        correct = sum(
            1 for a, b in zip(typed, self.sentence)
            if a == b
        )

        accuracy = (
            round(correct / len(typed) * 100)
            if typed else 100
        )

        self.wpm_label.config(text=f"WPM: {wpm}")
        self.accuracy_label.config(
            text=f"Accuracy: {accuracy}%"
        )

    def finish(self):

        if self.finished:
            return

        self.running = False
        self.finished = True

        typed = self.entry.get("1.0", "end-1c")
        elapsed = max(1, time.time() - self.start_time) if self.start_time else 1

        wpm = round(len(typed.split()) / (elapsed / 60))

        correct = sum(
            1 for a, b in zip(typed, self.sentence)
            if a == b
        )

        accuracy = round(
            correct / len(typed) * 100
        ) if typed else 0

        self.wpm_label.config(text=f"WPM: {wpm}")
        self.accuracy_label.config(
            text=f"Accuracy: {accuracy}%"
        )

        if wpm > self.best_score:
            self.best_score = wpm
            self.save_best()
            self.best_label.config(
                text=f"Best WPM: {self.best_score}"
            )

        self.result_label.config(
            text=f"Test Complete! WPM: {wpm} | Accuracy: {accuracy}%"
        )

        self.entry.config(state="disabled")

    def restart(self):

        self.running = False
        self.finished = False
        self.time_left = 60
        self.start_time = None

        self.entry.config(state="normal")
        self.entry.delete("1.0", "end")

        self.new_sentence()

        self.timer_label.config(text="Time: 60s")
        self.wpm_label.config(text="WPM: 0")
        self.accuracy_label.config(text="Accuracy: 100%")
        self.result_label.config(text="Start typing to begin!")

    def load_best(self):
        try:
            with open("best_score.json", "r") as file:
                return json.load(file).get("best_wpm", 0)
        except (FileNotFoundError, json.JSONDecodeError):
            return 0

    def save_best(self):
        with open("best_score.json", "w") as file:
            json.dump({"best_wpm": self.best_score}, file, indent=4)


root = tk.Tk()
app = TypingTest(root)
root.mainloop()
