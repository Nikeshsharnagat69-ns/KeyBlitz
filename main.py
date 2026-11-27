
import tkinter as tk
from tkinter import ttk, messagebox
import random
import time
import json
import os
import threading

try:
    import winsound
except ImportError:
    winsound = None

BEST_FILE = "best_score.json"

PASSAGES = {
    "Easy": [
        "Every morning I wake up early and drink a glass of water. I like to read books and learn new things. Practice makes us better every day.",
        "My family loves spending time together. We play games, watch movies, and share stories. A happy family makes life beautiful.",
        "The sun rises in the east and gives us light. Birds sing in the trees and flowers bloom in the garden. Nature makes our world beautiful."
    ],
    "Medium": [
        "Learning a new skill requires patience and regular practice. Small improvements every day can lead to great results. Never stop trying to achieve your goals.",
        "Technology has changed the way people communicate and work. Computers help us solve problems, organize information, and discover new opportunities.",
        "A successful person understands the value of time. Planning your daily activities can improve productivity and help you achieve your dreams."
    ],
    "Hard": [
        "Programming requires logical thinking, creativity, and consistent problem solving. Experienced developers understand that writing readable code is just as important as making it work.",
        "Modern technology provides extraordinary opportunities for communication, education, and innovation. However, responsible implementation is essential for creating a better digital future.",
        "Professional development involves continuous learning, effective communication, and adaptability. Extraordinary achievements are usually the result of determination and consistent effort."
    ]
}


class KeyBlitz:

    def __init__(self, root):
        self.root = root
        self.root.title("KeyBlitz - Typing Speed Test")
        self.root.geometry("1050x800")
        self.root.minsize(850, 700)
        self.root.configure(bg="#f4f5f9")

        self.duration = tk.IntVar(value=60)
        self.difficulty = tk.StringVar(value="Easy")
        self.sound_enabled = tk.BooleanVar(value=True)

        self.running = False
        self.finished = False
        self.start_time = None
        self.timer_job = None
        self.time_left = 60

        self.words = []
        self.current_index = 0
        self.correct_words = 0
        self.correct_chars = 0
        self.total_chars = 0

        self.best_score = self.load_best()

        # Prevent sound effects from overlapping.
        self.sound_lock = threading.Lock()

        self.create_ui()
        self.restart_test()

    # ---------------- BEST SCORE ----------------

    def load_best(self):
        try:
            with open(BEST_FILE, "r") as file:
                return json.load(file).get("best", 0)
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return 0

    def save_best(self):
        try:
            with open(BEST_FILE, "w") as file:
                json.dump({"best": self.best_score}, file)
        except OSError:
            pass

    # ---------------- UI ----------------

    def create_ui(self):

        header = tk.Frame(self.root, bg="white", height=65)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="⚡ KeyBlitz",
            font=("Arial", 24, "bold"),
            bg="white",
            fg="#222222"
        ).pack(side="left", padx=30)

        tk.Label(
            header,
            text="TYPING SPEED TEST",
            font=("Arial", 10, "bold"),
            bg="white",
            fg="#888888"
        ).pack(side="right", padx=30)

        main = tk.Frame(self.root, bg="#f4f5f9")
        main.pack(fill="both", expand=True, padx=35, pady=12)

        tk.Label(
            main,
            text="Test your typing skills",
            font=("Arial", 27, "bold"),
            bg="#f4f5f9",
            fg="#222222"
        ).pack(pady=(2, 3))

        tk.Label(
            main,
            text="Read the paragraph and type it correctly.",
            font=("Arial", 11),
            bg="#f4f5f9",
            fg="#777777"
        ).pack(pady=(0, 10))

        # Settings
        settings = tk.Frame(main, bg="#f4f5f9")
        settings.pack(pady=5)

        tk.Label(
            settings,
            text="Difficulty:",
            font=("Arial", 10, "bold"),
            bg="#f4f5f9"
        ).pack(side="left", padx=5)

        difficulty_box = ttk.Combobox(
            settings,
            textvariable=self.difficulty,
            values=["Easy", "Medium", "Hard"],
            state="readonly",
            width=12
        )
        difficulty_box.pack(side="left", padx=5)
        difficulty_box.bind("<<ComboboxSelected>>", self.settings_changed)

        tk.Label(
            settings,
            text="Time:",
            font=("Arial", 10, "bold"),
            bg="#f4f5f9"
        ).pack(side="left", padx=(20, 5))

        time_box = ttk.Combobox(
            settings,
            textvariable=self.duration,
            values=[15, 30, 60, 120],
            state="readonly",
            width=8
        )
        time_box.pack(side="left", padx=5)
        time_box.bind("<<ComboboxSelected>>", self.settings_changed)

        tk.Label(
            settings,
            text="seconds",
            bg="#f4f5f9",
            fg="#777777"
        ).pack(side="left")

        self.sound_toggle = ttk.Checkbutton(
            settings,
            text="Sound ON/OFF",
            variable=self.sound_enabled
        )
        self.sound_toggle.pack(side="left", padx=(18, 5))

        # Timer
        timer_card = tk.Frame(main, bg="white", padx=30, pady=7)
        timer_card.pack(pady=10)

        tk.Label(
            timer_card,
            text="TIME LEFT",
            font=("Arial", 9, "bold"),
            bg="white",
            fg="#888888"
        ).pack()

        self.timer_label = tk.Label(
            timer_card,
            text="60",
            font=("Arial", 27, "bold"),
            bg="white",
            fg="#eab308"
        )
        self.timer_label.pack()

        # Timer progress bar
        self.progress_canvas = tk.Canvas(
            timer_card,
            width=260,
            height=9,
            bg="#f1f1f1",
            highlightthickness=0,
            bd=0
        )
        self.progress_canvas.pack(pady=(5, 3))

        self.progress_canvas.create_rectangle(
            0, 0, 260, 9,
            fill="#f1f1f1",
            outline=""
        )

        self.progress_fill = self.progress_canvas.create_rectangle(
            0, 0, 260, 9,
            fill="#eab308",
            outline=""
        )

        # Statistics
        stats = tk.Frame(main, bg="#f4f5f9")
        stats.pack(fill="x", pady=7)

        self.wpm_label = self.make_stat(stats, "WPM", "0")
        self.cpm_label = self.make_stat(stats, "CPM", "0")
        self.accuracy_label = self.make_stat(stats, "ACCURACY", "100%")
        self.best_label = self.make_stat(
            stats, "BEST WPM", str(self.best_score)
        )

        # Typing input
        input_area = tk.Frame(main, bg="#f4f5f9")
        input_area.pack(fill="x", pady=(8, 10))

        tk.Label(
            input_area,
            text="YOUR TYPING BOX",
            font=("Arial", 11, "bold"),
            bg="#f4f5f9",
            fg="#333333"
        ).pack(anchor="w", pady=(0, 5))

        self.input_entry = tk.Entry(
            input_area,
            font=("Arial", 18),
            bg="white",
            fg="#222222",
            insertbackground="#222222",
            relief="solid",
            bd=2,
            highlightthickness=2,
            highlightbackground="#cccccc",
            highlightcolor="#eab308",
            state="normal",
            takefocus=True
        )
        self.input_entry.pack(fill="x", ipady=11)

        self.input_entry.bind("<KeyRelease>", self.on_typing)
        self.input_entry.bind("<space>", self.submit_word)
        self.input_entry.bind("<Return>", self.submit_word)

        tk.Label(
            input_area,
            text="Type one word at a time and press SPACE to continue.",
            font=("Arial", 9),
            bg="#f4f5f9",
            fg="#888888"
        ).pack(anchor="w", pady=4)

        # Paragraph display
        word_card = tk.Frame(
            main,
            bg="white",
            highlightbackground="#dddddd",
            highlightthickness=1
        )
        word_card.pack(fill="x", pady=8)

        tk.Label(
            word_card,
            text="TYPE THE PARAGRAPH BELOW",
            font=("Arial", 10, "bold"),
            bg="white",
            fg="#888888"
        ).pack(anchor="w", padx=15, pady=(10, 3))

        self.words_text = tk.Text(
            word_card,
            height=5,
            font=("Arial", 15),
            wrap="word",
            bg="white",
            fg="#555555",
            relief="flat",
            padx=15,
            pady=8,
            cursor="arrow",
            state="disabled"
        )
        self.words_text.pack(fill="x", padx=5, pady=5)

        self.words_text.tag_configure(
            "current",
            foreground="#222222",
            underline=True
        )
        self.words_text.tag_configure(
            "correct",
            foreground="#16a34a"
        )
        self.words_text.tag_configure(
            "incorrect",
            foreground="#ef4444"
        )

        # Buttons
        buttons = tk.Frame(main, bg="#f4f5f9")
        buttons.pack(pady=8)

        tk.Button(
            buttons,
            text="↻ Restart Test",
            font=("Arial", 11, "bold"),
            bg="#eab308",
            fg="#222222",
            relief="flat",
            padx=22,
            pady=9,
            cursor="hand2",
            command=self.restart_test
        ).pack(side="left", padx=7)

        tk.Button(
            buttons,
            text="Finish Test",
            font=("Arial", 11, "bold"),
            bg="#222222",
            fg="white",
            relief="flat",
            padx=22,
            pady=9,
            cursor="hand2",
            command=self.finish_test
        ).pack(side="left", padx=7)

    # ---------------- STAT CARDS ----------------

    def make_stat(self, parent, title, value):

        card = tk.Frame(
            parent,
            bg="white",
            highlightbackground="#eeeeee",
            highlightthickness=1
        )
        card.pack(side="left", fill="x", expand=True, padx=5)

        tk.Label(
            card,
            text=title,
            font=("Arial", 9, "bold"),
            bg="white",
            fg="#888888"
        ).pack(pady=(8, 2))

        label = tk.Label(
            card,
            text=value,
            font=("Arial", 21, "bold"),
            bg="white",
            fg="#222222"
        )
        label.pack(pady=(0, 8))

        return label

    # ---------------- PARAGRAPH ----------------

    def generate_words(self):

        passages = PASSAGES[self.difficulty.get()]
        paragraph = " ".join(
            random.sample(passages, len(passages))
        )

        self.words = paragraph.split()
        self.current_index = 0

        self.display_words()

    def display_words(self):

        self.words_text.config(state="normal")
        self.words_text.delete("1.0", tk.END)

        for i, word in enumerate(self.words):
            start = self.words_text.index(tk.END)
            self.words_text.insert(tk.END, word + " ")
            end = self.words_text.index(tk.END)

            self.words_text.tag_add(
                f"word_{i}",
                start,
                f"{end}-1c"
            )

        self.words_text.config(state="disabled")
        self.highlight_word()

    def highlight_word(self):

        self.words_text.config(state="normal")
        self.words_text.tag_remove("current", "1.0", tk.END)

        if self.current_index < len(self.words):
            ranges = self.words_text.tag_ranges(
                f"word_{self.current_index}"
            )

            if len(ranges) >= 2:
                self.words_text.tag_add(
                    "current",
                    ranges[0],
                    ranges[1]
                )
                self.words_text.see(ranges[0])

        self.words_text.config(state="disabled")

    def color_word(self, index, color):

        ranges = self.words_text.tag_ranges(f"word_{index}")

        if len(ranges) >= 2:
            self.words_text.config(state="normal")
            self.words_text.tag_add(
                color,
                ranges[0],
                ranges[1]
            )
            self.words_text.config(state="disabled")

    # ---------------- SOUND EFFECTS ----------------

    def play_sound(self, sound_type):
        """
        Play different sound patterns in a background thread.
        This prevents typing and the timer from freezing.
        """

        if not self.sound_enabled.get():
            return

        if winsound is None:
            return

        sound_patterns = {
            # Correct word: two high positive notes
            "correct": [
                (880, 70),
                (1175, 100)
            ],

            # Incorrect word: two low error notes
            "incorrect": [
                (220, 130),
                (165, 170)
            ],

            # Finished test: four ascending success notes
            "finish": [
                (523, 100),
                (659, 100),
                (784, 100),
                (1047, 220)
            ]
        }

        pattern = sound_patterns.get(sound_type)

        if not pattern:
            return

        def sound_worker():
            # Lock prevents different sound patterns from overlapping.
            with self.sound_lock:
                for frequency, duration in pattern:
                    if not self.sound_enabled.get():
                        break

                    try:
                        winsound.Beep(frequency, duration)
                    except Exception:
                        break

                    time.sleep(0.025)

        threading.Thread(
            target=sound_worker,
            daemon=True
        ).start()

    # ---------------- TYPING ----------------

    def on_typing(self, event=None):

        if self.finished:
            return

        if self.input_entry.get() and not self.running:
            self.start_timer()

        self.update_stats()

    def submit_word(self, event=None):

        if self.finished:
            return "break"

        typed_word = self.input_entry.get().strip()

        if not typed_word:
            return "break"

        if not self.running:
            self.start_timer()

        if self.current_index >= len(self.words):
            return "break"

        correct_word = self.words[self.current_index]

        self.total_chars += len(typed_word) + 1

        matched = sum(
            1 for a, b in zip(typed_word, correct_word)
            if a == b
        )

        self.correct_chars += matched

        if typed_word == correct_word:
            self.correct_words += 1
            self.color_word(self.current_index, "correct")
            self.play_sound("correct")
        else:
            self.color_word(self.current_index, "incorrect")
            self.play_sound("incorrect")

        self.current_index += 1

        self.input_entry.delete(0, tk.END)

        if self.current_index < len(self.words):
            self.highlight_word()

        self.update_stats()
        self.input_entry.focus_set()

        return "break"

    # ---------------- TIMER ----------------

    def start_timer(self):

        if self.running or self.finished:
            return

        self.running = True
        self.start_time = time.time()

        self.countdown()

    def countdown(self):

        if not self.running:
            return

        elapsed = time.time() - self.start_time

        self.time_left = max(
            0,
            self.duration.get() - int(elapsed)
        )

        self.timer_label.config(text=str(self.time_left))
        self.update_timer_animation()

        if self.time_left <= 0:
            self.finish_test()
            return

        self.timer_job = self.root.after(
            200,
            self.countdown
        )

    def update_timer_animation(self):

        total_time = max(int(self.duration.get()), 1)

        remaining_ratio = max(
            0,
            min(1, self.time_left / total_time)
        )

        bar_width = 260 * remaining_ratio

        bar_color = (
            "#ef4444"
            if self.time_left <= 10
            else "#eab308"
        )

        self.progress_canvas.coords(
            self.progress_fill,
            0, 0,
            bar_width, 9
        )

        self.progress_canvas.itemconfig(
            self.progress_fill,
            fill=bar_color
        )

        if self.time_left <= 10:
            pulse_color = (
                "#ef4444"
                if int(time.time() * 2) % 2 == 0
                else "#f97316"
            )
            self.timer_label.config(fg=pulse_color)
        else:
            self.timer_label.config(fg="#eab308")

    # ---------------- STATISTICS ----------------

    def update_stats(self):

        elapsed = 0

        if self.start_time:
            elapsed = time.time() - self.start_time

        minutes = max(elapsed / 60, 1 / 60)

        typed_chars = (
            self.total_chars +
            len(self.input_entry.get())
        )

        cpm = int(typed_chars / minutes)

        wpm = int(
            (self.correct_chars / 5) / minutes
        )

        accuracy = 100

        if typed_chars > 0:
            accuracy = min(
                100,
                int(self.correct_chars / typed_chars * 100)
            )

        self.wpm_label.config(text=str(wpm))
        self.cpm_label.config(text=str(cpm))
        self.accuracy_label.config(text=f"{accuracy}%")

        if wpm > self.best_score:
            self.best_score = wpm
            self.best_label.config(text=str(wpm))
            self.save_best()

    # ---------------- RESTART ----------------

    def settings_changed(self, event=None):
        self.restart_test()

    def restart_test(self):

        if self.timer_job:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None

        self.running = False
        self.finished = False
        self.start_time = None

        self.time_left = int(self.duration.get())

        self.correct_words = 0
        self.correct_chars = 0
        self.total_chars = 0

        self.timer_label.config(
            text=str(self.time_left),
            fg="#eab308"
        )

        self.update_timer_animation()

        self.wpm_label.config(text="0")
        self.cpm_label.config(text="0")
        self.accuracy_label.config(text="100%")
        self.best_label.config(text=str(self.best_score))

        self.input_entry.config(state="normal")
        self.input_entry.delete(0, tk.END)

        self.generate_words()

        self.root.after(
            200,
            self.input_entry.focus_set
        )

    # ---------------- FINISH ----------------

    def finish_test(self):

        if self.finished:
            return

        self.running = False
        self.finished = True

        if self.timer_job:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None

        self.update_stats()

        self.input_entry.config(state="disabled")

        self.play_sound("finish")

        self.words_text.config(state="normal")
        self.words_text.tag_remove(
            "current",
            "1.0",
            tk.END
        )
        self.words_text.config(state="disabled")

        messagebox.showinfo(
            "KeyBlitz - Result",
            "Typing Test Completed!\n\n"
            f"WPM: {self.wpm_label.cget('text')}\n"
            f"CPM: {self.cpm_label.cget('text')}\n"
            f"Accuracy: {self.accuracy_label.cget('text')}\n"
            f"Best WPM: {self.best_score}"
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = KeyBlitz(root)
    root.mainloop()
