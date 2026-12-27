"""CodSoft Task 4: Rock, Paper, Scissors."""
import random
import tkinter as tk

BG, INK, BLUE, WHITE, MUTED = "#F4F6FA", "#17233A", "#375CD8", "#FFFFFF", "#59667D"
CHOICES = ("Rock", "Paper", "Scissors")
BEATS = {"Rock": "Scissors", "Paper": "Rock", "Scissors": "Paper"}


def determine_winner(player, computer):
    """Return Win, Lose or Tie for a valid pair of choices."""
    if player not in CHOICES or computer not in CHOICES:
        raise ValueError("Choose Rock, Paper or Scissors.")
    if player == computer:
        return "Tie"
    if BEATS[player] == computer:
        return "Win"
    return "Lose"


class Game:
    def __init__(self, root):
        self.root = root
        root.title("RPS Arena | CodSoft")
        root.geometry("700x550")
        root.minsize(520, 490)
        root.configure(bg=BG)
        self.score = {"Win": 0, "Lose": 0, "Tie": 0}
        self.buttons = []
        self.ready = True
        header = tk.Frame(root, bg=INK, padx=24, pady=20)
        header.pack(fill="x")
        tk.Label(header, text="RPS ARENA", bg=INK, fg=WHITE,
                 font=("Segoe UI", 25, "bold")).pack(anchor="w")
        tk.Label(header, text="TASK 04  •  Rock / Paper / Scissors",
                 bg=INK, fg="#B6C5E2", font=("Segoe UI", 11)).pack(anchor="w")
        card = tk.Frame(root, bg=WHITE, padx=24, pady=18)
        card.pack(fill="both", expand=True, padx=24, pady=18)
        self.score_label = tk.Label(card, bg=WHITE, fg=BLUE,
                                    font=("Segoe UI", 13, "bold"))
        self.score_label.pack(pady=(0, 16))
        self.result = tk.Label(card, text="Make your move!", bg=WHITE,
                               fg=INK, font=("Segoe UI", 24, "bold"))
        self.result.pack(pady=(0, 8))
        self.detail = tk.Label(card, text="Choose one of the three options below.",
                               bg=WHITE, fg=MUTED, font=("Segoe UI", 11))
        self.detail.pack()
        actions = tk.Frame(card, bg=WHITE)
        actions.pack(fill="x", pady=22)
        for choice in CHOICES:
            b = tk.Button(actions, text=choice, command=lambda c=choice: self.play(c),
                          bg=BLUE, fg=WHITE, activebackground="#2648B9", activeforeground=WHITE,
                          relief="flat", cursor="hand2", font=("Segoe UI", 12, "bold"), pady=12)
            b.pack(side="left", fill="x", expand=True, padx=4)
            self.buttons.append(b)
        bottom = tk.Frame(card, bg=WHITE)
        bottom.pack(fill="x")
        self.again = tk.Button(bottom, text="Play again", command=self.next_round,
                               state="disabled", bg="#E9EEFF", fg=BLUE, relief="flat",
                               font=("Segoe UI", 11, "bold"), padx=20, pady=8)
        self.again.pack(side="left")
        tk.Button(bottom, text="Reset score", command=self.reset,
                  bg=WHITE, fg=MUTED, relief="flat", font=("Segoe UI", 11),
                  padx=12, pady=8).pack(side="right")
        self.update_score()

    def update_score(self):
        self.score_label.config(text=f"Wins: {self.score['Win']}     Losses: {self.score['Lose']}     Ties: {self.score['Tie']}")

    def play(self, choice):
        if not self.ready:
            return
        computer = random.choice(CHOICES)
        result = determine_winner(choice, computer)
        self.score[result] += 1
        title, color = {"Win": ("You win!", "#087F69"), "Lose": ("Computer wins", "#A83242"),
                        "Tie": ("It's a tie!", BLUE)}[result]
        self.result.config(text=title, fg=color)
        self.detail.config(text=f"You chose {choice}  •  Computer chose {computer}")
        self.ready = False
        for button in self.buttons:
            button.config(state="disabled")
        self.again.config(state="normal")
        self.update_score()

    def next_round(self):
        self.ready = True
        self.result.config(text="Make your move!", fg=INK)
        self.detail.config(text="Choose one of the three options below.")
        for button in self.buttons:
            button.config(state="normal")
        self.again.config(state="disabled")

    def reset(self):
        self.score = {"Win": 0, "Lose": 0, "Tie": 0}
        self.update_score()
        self.next_round()


if __name__ == "__main__":
    root = tk.Tk()
    Game(root)
    root.mainloop()
