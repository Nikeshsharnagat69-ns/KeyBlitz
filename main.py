
import tkinter as tk
import random
import time

sentences = [
    "Python is a powerful programming language.",
    "Practice makes a person perfect.",
    "Coding is fun and creative.",
    "Never stop learning new things.",
    "Technology makes life easier."
]

class TypingTest:
    def __init__(self, root):
        self.root = root
        self.root.title("Typing Speed Tester")
        self.root.geometry("600x450")
        self.root.configure(bg="#1e1e2e")

        self.start_time = None
        self.time_left = 60
        self.running = False

        tk.Label(
            root, text="Typing Speed Tester",
            font=("Arial", 24, "bold"),
            bg="#1e1e2e", fg="white"
        ).pack(pady=20)

        self.text = random.choice(sentences)

        tk.Label(
            root, text=self.text,
            font=("Arial", 14),
            bg="#1e1e2e", fg="#89b4fa",
            wraplength=500
        ).pack(pady=20)

        self.entry = tk.Text(
            root, height=5, width=55,
            font=("Arial", 12)
        )
        self.entry.pack(pady=10)

        self.entry.bind("<KeyPress>", self.start_test)

        self.timer_label = tk.Label(
            root, text="Time: 60",
            font=("Arial", 18),
            bg="#1e1e2e", fg="white"
        )
        self.timer_label.pack(pady=10)

        tk.Button(
            root, text="Check Result",
            command=self.show_result,
            bg="#89b4fa", fg="black"
        ).pack(pady=10)

        self.result = tk.Label(
            root, text="Start typing!",
            font=("Arial", 14),
            bg="#1e1e2e", fg="#a6e3a1"
        )
        self.result.pack(pady=15)

    def start_test(self, event):
        if not self.running:
            self.running = True
            self.start_time = time.time()
            self.update_timer()

    def update_timer(self):
        if self.time_left > 0 and self.running:
            self.timer_label.config(
                text=f"Time: {self.time_left}"
            )
            self.time_left -= 1
            self.root.after(1000, self.update_timer)
        else:
            self.running = False
            self.show_result()

    def show_result(self):
        typed = self.entry.get("1.0", "end-1c")

        if not typed.strip():
            self.result.config(text="Please type something!")
            return

        elapsed = max(1, 60 - self.time_left)
        words = len(typed.split())
        wpm = round(words / (elapsed / 60))

        correct = sum(
            1 for a, b in zip(typed, self.text)
            if a == b
        )

        accuracy = round(
            (correct / len(typed)) * 100
        )

        self.running = False

        self.result.config(
            text=f"WPM: {wpm} | Accuracy: {accuracy}%"
        )

root = tk.Tk()
app = TypingTest(root)
root.mainloop()
