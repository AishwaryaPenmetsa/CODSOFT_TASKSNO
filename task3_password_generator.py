"""CodSoft Task 3: secure random password generator with a Tkinter interface."""
import secrets
import string
import tkinter as tk

BG, INK, BLUE, WHITE = "#F4F6FA", "#17233A", "#375CD8", "#FFFFFF"
MUTED, RED = "#59667D", "#A83242"
GROUPS = {
    "Uppercase (A–Z)": string.ascii_uppercase,
    "Lowercase (a–z)": string.ascii_lowercase,
    "Numbers (0–9)": string.digits,
    "Symbols (!@#$...)": string.punctuation,
}


def generate_password(length, selected_groups):
    """Select one character from every chosen group, then fill and securely shuffle."""
    if isinstance(length, bool) or not isinstance(length, int) or not 4 <= length <= 256:
        raise ValueError("Choose a whole-number length between 4 and 256.")
    if not selected_groups:
        raise ValueError("Select at least one character type.")
    if any(name not in GROUPS for name in selected_groups):
        raise ValueError("Unknown character type.")
    selected = [GROUPS[name] for name in dict.fromkeys(selected_groups)]
    if length < len(selected):
        raise ValueError("Length must allow all chosen character types.")
    # Ensure each chosen class appears at least once.
    password = [secrets.choice(group) for group in selected]
    pool = "".join(selected)
    password.extend(secrets.choice(pool) for _ in range(length - len(password)))
    secrets.SystemRandom().shuffle(password)
    return "".join(password)


class PasswordGenerator:
    def __init__(self, root):
        self.root = root
        root.title("KeyForge | CodSoft Task 3")
        root.geometry("630x665")
        root.minsize(570, 610)
        root.configure(bg=BG)
        self.length = tk.StringVar(value="16")
        self.options = {name: tk.BooleanVar(value=True) for name in GROUPS}
        self.result = tk.StringVar()
        self.status = tk.StringVar(value="Choose length and complexity, then generate.")

        banner = tk.Frame(root, bg=INK, padx=24, pady=19)
        banner.pack(fill="x")
        tk.Label(banner, text="KeyForge", bg=INK, fg=WHITE,
                 font=("Segoe UI", 25, "bold")).pack(anchor="w")
        tk.Label(banner, text="CODSOFT  •  PYTHON / TASK 03", bg=INK, fg="#9EADC6",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        card = tk.Frame(root, bg=WHITE, padx=24, pady=18)
        card.pack(fill="both", expand=True, padx=24, pady=18)
        tk.Label(card, text="Password length (4–256)", bg=WHITE, fg=INK,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(2, 6))
        tk.Spinbox(card, from_=4, to=256, textvariable=self.length, font=("Segoe UI", 14),
                   bg=BG, fg=INK, relief="flat", highlightthickness=1,
                   highlightbackground="#E0E6F0").pack(fill="x", ipady=5)
        tk.Label(card, text="Include character types", bg=WHITE, fg=INK,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(14, 4))
        for name, variable in self.options.items():
            tk.Checkbutton(card, text=name, variable=variable, bg=WHITE, fg=INK,
                           activebackground=WHITE, selectcolor=WHITE,
                           font=("Segoe UI", 11)).pack(anchor="w")

        panel = tk.Frame(card, bg="#E9EEFF", padx=16, pady=12)
        panel.pack(fill="x", pady=(16, 12))
        tk.Label(panel, text="GENERATED PASSWORD", bg="#E9EEFF", fg=BLUE,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Entry(panel, textvariable=self.result, state="readonly", readonlybackground="#E9EEFF",
                 fg=INK, font=("Consolas", 16), relief="flat").pack(fill="x", pady=(8, 0))

        controls = tk.Frame(card, bg=WHITE)
        controls.pack(fill="x")
        tk.Button(controls, text="Generate", command=self.run, bg=BLUE, fg=WHITE,
                  relief="flat", font=("Segoe UI", 11, "bold"), pady=9).pack(side="left", expand=True, fill="x")
        self.copy_button = tk.Button(controls, text="Copy", command=self.copy, bg="#E9EEFF", fg=BLUE,
                                     relief="flat", font=("Segoe UI", 11, "bold"), pady=9, state="disabled")
        self.copy_button.pack(side="left", padx=(10, 0))
        self.status_label = tk.Label(card, textvariable=self.status, bg=WHITE, fg=MUTED,
                                     font=("Segoe UI", 10), justify="left", wraplength=480)
        self.status_label.pack(anchor="w", pady=(12, 0))
        tk.Label(card, text="Generated locally. Nothing is stored by the app. Use at least 16 characters for important accounts.",
                 bg=WHITE, fg=MUTED, font=("Segoe UI", 9), justify="left", wraplength=480).pack(anchor="w", pady=(9, 0))
        root.bind("<Return>", lambda event: self.run())

    def run(self):
        try:
            try:
                length = int(self.length.get())
            except ValueError:
                raise ValueError("Choose a whole-number length between 4 and 256.") from None
            selected = [name for name, variable in self.options.items() if variable.get()]
            password = generate_password(length, selected)
        except ValueError as error:
            self.result.set("")
            self.copy_button.configure(state="disabled")
            self.status.set(str(error))
            self.status_label.configure(fg=RED)
        else:
            self.result.set(password)
            self.copy_button.configure(state="normal")
            self.status.set(f"Generated {length} characters using {len(selected)} character types.")
            self.status_label.configure(fg="#087F69")

    def copy(self):
        if self.result.get():
            self.root.clipboard_clear()
            self.root.clipboard_append(self.result.get())
            self.status.set("Copied. Your system clipboard may retain this password.")
            self.status_label.configure(fg=MUTED)


if __name__ == "__main__":
    root = tk.Tk()
    PasswordGenerator(root)
    root.mainloop()
