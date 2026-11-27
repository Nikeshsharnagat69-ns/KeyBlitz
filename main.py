
import tkinter as tk
from tkinter import ttk
import random
import time
import json
import os


# ================= SENTENCES =================

difficulty_sentences = {
    "Easy": [
        "Python is easy to learn.",
        "Practice makes a person perfect.",
        "I love programming.",
        "Coding is fun and creative.",
        "Never stop learning new things.",
        "Technology makes life easier."
    ],

    "Medium": [
        "Python is a powerful programming language.",
        "Technology makes our daily life easier.",
        "Consistent practice improves typing speed.",
        "Programming improves problem solving skills.",
        "Success comes from consistent practice."
    ],

    "Hard": [
        "Artificial intelligence is transforming the modern technological world.",
        "Successful programmers continuously improve their logical thinking abilities.",
        "Consistency and dedication are essential for achieving professional excellence.",
        "Software development requires creativity, patience and problem solving skills.",
        "Cybersecurity protects digital systems from unauthorized access and malicious attacks."
    ]
}


# ================= MAIN CLASS =================

class TypingTest:

    def __init__(self, root):

        self.root = root
        self.root.title("KeyBlitz - Typing Speed Tester")
        self.root.geometry("750x750")
        self.root.configure(bg="#1e1e2e")
        self.root.resizable(False, False)

        self.total_time = 60
        self.time_left = 60

        self.running = False
        self.finished = False

        self.start_time = None
        self.end_time = None
        self.timer_job = None

        self.difficulty = tk.StringVar(value="Easy")
        self.timer_choice = tk.StringVar(value="60")

        self.best_score = self.load_best()

        self.create_ui()
        self.new_sentence()

    # ================= UI =================

    def create_ui(self):

        tk.Label(
            self.root,
            text="⚡ KEYBLITZ",
            font=("Arial", 30, "bold"),
            bg="#1e1e2e",
            fg="#89b4fa"
        ).pack(pady=15)

        tk.Label(
            self.root,
            text="Improve your typing speed!",
            font=("Arial", 13),
            bg="#1e1e2e",
            fg="white"
        ).pack()

        # Difficulty Selection

        tk.Label(
            self.root,
            text="Select Difficulty",
            font=("Arial", 12, "bold"),
            bg="#1e1e2e",
            fg="white"
        ).pack(pady=8)

        self.difficulty_menu = ttk.Combobox(
            self.root,
            textvariable=self.difficulty,
            values=["Easy", "Medium", "Hard"],
            state="readonly",
            font=("Arial", 12),
            width=15
        )

        self.difficulty_menu.pack(pady=5)

        self.difficulty_menu.bind(
            "<<ComboboxSelected>>",
            self.change_difficulty
        )

        # Timer Selection

        tk.Label(
            self.root,
            text="Select Test Duration",
            font=("Arial", 12, "bold"),
            bg="#1e1e2e",
            fg="white"
        ).pack(pady=8)

        self.timer_menu = ttk.Combobox(
            self.root,
            textvariable=self.timer_choice,
            values=["15", "30", "60", "120"],
            state="readonly",
            font=("Arial", 12),
            width=15
        )

        self.timer_menu.pack(pady=5)

        self.timer_menu.bind(
            "<<ComboboxSelected>>",
            self.change_timer
        )

        # Timer Display

        self.timer_label = tk.Label(
            self.root,
            text="Time: 60s",
            font=("Arial", 22, "bold"),
            bg="#1e1e2e",
            fg="#f9e2af"
        )

        self.timer_label.pack(pady=12)

        # Progress Bar

        self.progress = ttk.Progressbar(
            self.root,
            length=580,
            maximum=self.total_time,
            value=self.total_time
        )

        self.progress.pack(pady=8)

        # Sentence Display

        self.sentence_label = tk.Label(
            self.root,
            text="",
            font=("Arial", 15),
            bg="#313244",
            fg="#cdd6f4",
            wraplength=620,
            padx=20,
            pady=25
        )

        self.sentence_label.pack(
            padx=30,
            fill="x",
            pady=15
        )

        # Typing Area

        self.entry = tk.Text(
            self.root,
            height=5,
            width=70,
            font=("Arial", 13),
            bg="#45475a",
            fg="white",
            insertbackground="white",
            wrap="word"
        )

        self.entry.pack(pady=15)

        self.entry.tag_config(
            "correct",
            foreground="#a6e3a1"
        )

        self.entry.tag_config(
            "incorrect",
            foreground="#f38ba8"
        )

        self.entry.bind(
            "<KeyRelease>",
            self.update_stats
        )

        # Statistics

        stats = tk.Frame(
            self.root,
            bg="#1e1e2e"
        )

        stats.pack(pady=12)

        self.wpm_label = tk.Label(
            stats,
            text="WPM: 0",
            font=("Arial", 17, "bold"),
            bg="#1e1e2e",
            fg="#a6e3a1"
        )

        self.wpm_label.grid(
            row=0,
            column=0,
            padx=25
        )

        self.accuracy_label = tk.Label(
            stats,
            text="Accuracy: 100%",
            font=("Arial", 17, "bold"),
            bg="#1e1e2e",
            fg="#89b4fa"
        )

        self.accuracy_label.grid(
            row=0,
            column=1,
            padx=25
        )

        # Best Score

        self.best_label = tk.Label(
            self.root,
            text=f"Best WPM: {self.best_score}",
            font=("Arial", 15, "bold"),
            bg="#1e1e2e",
            fg="#f5c2e7"
        )

        self.best_label.pack(pady=10)

        # Buttons

        buttons = tk.Frame(
            self.root,
            bg="#1e1e2e"
        )

        buttons.pack(pady=12)

        tk.Button(
            buttons,
            text="Restart Test",
            command=self.restart,
            font=("Arial", 12, "bold"),
            bg="#89b4fa",
            fg="#11111b",
            padx=18,
            pady=7
        ).grid(
            row=0,
            column=0,
            padx=10
        )

        tk.Button(
            buttons,
            text="Finish Test",
            command=self.finish,
            font=("Arial", 12, "bold"),
            bg="#a6e3a1",
            fg="#11111b",
            padx=18,
            pady=7
        ).grid(
            row=0,
            column=1,
            padx=10
        )

        # Result

        self.result_label = tk.Label(
            self.root,
            text="Start typing to begin!",
            font=("Arial", 13),
            bg="#1e1e2e",
            fg="white"
        )

        self.result_label.pack(pady=12)

    # ================= NEW SENTENCE =================

    def new_sentence(self):

        level = self.difficulty.get()

        self.sentence = random.choice(
            difficulty_sentences[level]
        )

        self.sentence_label.config(
            text=self.sentence
        )

    # ================= DIFFICULTY =================

    def change_difficulty(self, event=None):

        if self.running or self.finished:
            return

        self.restart()

    # ================= TIMER SELECTION =================

    def change_timer(self, event=None):

        if self.running or self.finished:
            return

        self.total_time = int(
            self.timer_choice.get()
        )

        self.restart()

    # ================= START TEST =================

    def start_test(self, event=None):

        if not self.running and not self.finished:

            self.running = True

            self.start_time = time.time()

            self.end_time = (
                self.start_time + self.total_time
            )

            self.update_timer()

    # ================= UPDATE TIMER =================

    def update_timer(self):

        if not self.running:
            return

        self.time_left = max(
            0,
            int(self.end_time - time.time() + 0.999)
        )

        self.timer_label.config(
            text=f"Time: {self.time_left}s"
        )

        self.progress["value"] = self.time_left

        if self.time_left <= 0:

            self.finish()

        else:

            self.timer_job = self.root.after(
                100,
                self.update_timer
            )

    # ================= LIVE STATISTICS =================

    def update_stats(self, event=None):

        if self.finished:
            return

        self.start_test()

        typed = self.entry.get(
            "1.0",
            "end-1c"
        )

        self.entry.tag_remove(
            "correct",
            "1.0",
            "end"
        )

        self.entry.tag_remove(
            "incorrect",
            "1.0",
            "end"
        )

        for i, char in enumerate(typed):

            start = f"1.0+{i}c"
            end = f"1.0+{i+1}c"

            if (
                i < len(self.sentence)
                and char == self.sentence[i]
            ):

                self.entry.tag_add(
                    "correct",
                    start,
                    end
                )

            else:

                self.entry.tag_add(
                    "incorrect",
                    start,
                    end
                )

        elapsed = max(
            1,
            time.time() - self.start_time
        )

        correct_chars = sum(
            1 for i, char in enumerate(typed)
            if (
                i < len(self.sentence)
                and char == self.sentence[i]
            )
        )

        wpm = round(
            len(typed.split()) / (elapsed / 60)
        )

        accuracy = (
            round(
                correct_chars / len(typed) * 100
            )
            if typed else 100
        )

        self.wpm_label.config(
            text=f"WPM: {wpm}"
        )

        self.accuracy_label.config(
            text=f"Accuracy: {accuracy}%"
        )

    # ================= FINISH TEST =================

    def finish(self):

        if self.finished:
            return

        self.running = False
        self.finished = True

        if self.timer_job is not None:

            self.root.after_cancel(
                self.timer_job
            )

            self.timer_job = None

        typed = self.entry.get(
            "1.0",
            "end-1c"
        )

        elapsed = (
            min(
                self.total_time,
                time.time() - self.start_time
            )
            if self.start_time else 0
        )

        elapsed = max(1, elapsed)

        correct_chars = sum(
            1 for i, char in enumerate(typed)
            if (
                i < len(self.sentence)
                and char == self.sentence[i]
            )
        )

        wpm = round(
            len(typed.split()) / (elapsed / 60)
        )

        accuracy = (
            round(
                correct_chars / len(typed) * 100
            )
            if typed else 0
        )

        self.wpm_label.config(
            text=f"WPM: {wpm}"
        )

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
            text=(
                f"Test Complete! WPM: {wpm} | "
                f"Accuracy: {accuracy}%"
            )
        )

        self.entry.config(
            state="disabled"
        )

    # ================= RESTART TEST =================

    def restart(self):

        if self.timer_job is not None:

            self.root.after_cancel(
                self.timer_job
            )

            self.timer_job = None

        self.running = False
        self.finished = False

        self.total_time = int(
            self.timer_choice.get()
        )

        self.time_left = self.total_time

        self.start_time = None
        self.end_time = None

        self.entry.config(
            state="normal"
        )

        self.entry.delete(
            "1.0",
            "end"
        )

        self.new_sentence()

        self.timer_label.config(
            text=f"Time: {self.total_time}s"
        )

        self.progress["maximum"] = self.total_time

        self.progress["value"] = self.total_time

        self.wpm_label.config(
            text="WPM: 0"
        )

        self.accuracy_label.config(
            text="Accuracy: 100%"
        )

        self.result_label.config(
            text="Start typing to begin!"
        )

    # ================= LOAD BEST SCORE =================

    def load_best(self):

        try:

            with open(
                "best_score.json",
                "r"
            ) as file:

                data = json.load(file)

                return data.get(
                    "best_wpm",
                    0
                )

        except (
            FileNotFoundError,
            json.JSONDecodeError,
            OSError
        ):

            return 0

    # ================= SAVE BEST SCORE =================

    def save_best(self):

        try:

            with open(
                "best_score.json",
                "w"
            ) as file:

                json.dump(
                    {"best_wpm": self.best_score},
                    file,
                    indent=4
                )

        except OSError:

            self.result_label.config(
                text="Could not save best score!"
            )


# ================= RUN APPLICATION =================

if __name__ == "__main__":

    root = tk.Tk()

    app = TypingTest(root)

    root.mainloop()
