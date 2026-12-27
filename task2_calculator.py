"""CodSoft Task 2: Decimal calculator with a simple Tkinter interface."""
import tkinter as tk
from tkinter import ttk
from decimal import Decimal, DecimalException, localcontext

BG, INK, BLUE, WHITE = "#F4F6FA", "#17233A", "#375CD8", "#FFFFFF"
MUTED, RED = "#59667D", "#A83242"
OPERATIONS = ("Add (+)", "Subtract (−)", "Multiply (×)", "Divide (÷)")


def parse_number(value):
    """Convert a text input to a finite decimal number."""
    try:
        number = Decimal(value.strip())
    except (DecimalException, ValueError):
        raise ValueError("Please enter a valid number.") from None
    if not number.is_finite():
        raise ValueError("Please enter a finite number.")
    if number != 0 and abs(number.adjusted()) > 100:
        raise ValueError("Numbers must be between 1e-100 and 1e100 in magnitude.")
    return number


def calculate(first, second, operation):
    """Apply an arithmetic operation to two user-provided numbers."""
    a, b = parse_number(first), parse_number(second)
    with localcontext() as context:
        context.prec = 28
        if operation == "+":
            return a + b
        elif operation == "-":
            return a - b
        elif operation == "*":
            return a * b
        elif operation == "/":
            if b == 0:
                raise ValueError("Cannot divide by zero.")
            return a / b
    raise ValueError("Please select a valid operation.")


def format_result(result):
    if result == 0:
        return "0"
    # Keep very large or tiny results readable; ordinary numbers use plain digits.
    if result.adjusted() < -8 or result.adjusted() > 20:
        return str(result.normalize())
    return format(result.normalize(), "f")


class Calculator:
    def __init__(self, root):
        self.root = root
        root.title("CalcDesk | CodSoft Task 2")
        root.geometry("580x620")
        root.minsize(540, 570)
        root.configure(bg=BG)
        self.first = tk.StringVar()
        self.second = tk.StringVar()
        self.operation = tk.StringVar(value=OPERATIONS[0])
        self.result = tk.StringVar(value="—")
        self.status = tk.StringVar(value="Enter two numbers and choose an operation.")

        banner = tk.Frame(root, bg=INK, padx=24, pady=19)
        banner.pack(fill="x")
        tk.Label(banner, text="CalcDesk", bg=INK, fg=WHITE,
                 font=("Segoe UI", 25, "bold")).pack(anchor="w")
        tk.Label(banner, text="CODSOFT  •  PYTHON / TASK 02", bg=INK, fg="#9EADC6",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        card = tk.Frame(root, bg=WHITE, padx=24, pady=18)
        card.pack(fill="both", expand=True, padx=24, pady=18)
        self.entry(card, "First number", self.first)
        self.entry(card, "Second number", self.second)
        tk.Label(card, text="Operation", bg=WHITE, fg=INK,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(6, 4))
        ttk.Combobox(card, values=OPERATIONS, state="readonly",
                     textvariable=self.operation, font=("Segoe UI", 12)).pack(fill="x", ipady=4)

        controls = tk.Frame(card, bg=WHITE)
        controls.pack(fill="x", pady=17)
        tk.Button(controls, text="Calculate", command=self.run, bg=BLUE, fg=WHITE,
                  relief="flat", font=("Segoe UI", 11, "bold"), pady=9).pack(side="left", expand=True, fill="x")
        tk.Button(controls, text="Clear", command=self.clear, bg="#E9EEFF", fg=BLUE,
                  relief="flat", font=("Segoe UI", 11, "bold"), pady=9).pack(side="left", padx=(10, 0))

        panel = tk.Frame(card, bg="#E9EEFF", padx=16, pady=12)
        panel.pack(fill="x")
        tk.Label(panel, text="RESULT", bg="#E9EEFF", fg=BLUE,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Entry(panel, textvariable=self.result, state="readonly", readonlybackground="#E9EEFF",
                 fg=INK, font=("Consolas", 18, "bold"), relief="flat").pack(fill="x", pady=6)
        self.status_label = tk.Label(card, textvariable=self.status, bg=WHITE, fg=MUTED,
                                     font=("Segoe UI", 10), justify="left", wraplength=440)
        self.status_label.pack(anchor="w", pady=(13, 0))
        root.bind("<Return>", lambda event: self.run())
        root.bind("<Escape>", lambda event: self.clear())

    def entry(self, parent, title, variable):
        tk.Label(parent, text=title, fg=INK, bg=WHITE,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(6, 4))
        tk.Entry(parent, textvariable=variable, bg=BG, fg=INK, relief="flat",
                 highlightthickness=1, highlightbackground="#E0E6F0",
                 font=("Segoe UI", 14)).pack(fill="x", ipady=6)

    def run(self):
        symbols = dict(zip(OPERATIONS, ("+", "-", "*", "/")))
        try:
            value = calculate(self.first.get(), self.second.get(), symbols[self.operation.get()])
            self.result.set(format_result(value))
        except (ValueError, DecimalException, KeyError) as error:
            self.result.set("—")
            self.status.set(str(error) if isinstance(error, ValueError) else "Calculation failed. Check your inputs.")
            self.status_label.configure(fg=RED)
        else:
            self.status.set("Calculation complete. Select and copy the result if needed.")
            self.status_label.configure(fg="#087F69")

    def clear(self):
        self.first.set("")
        self.second.set("")
        self.operation.set(OPERATIONS[0])
        self.result.set("—")
        self.status.set("Enter two numbers and choose an operation.")
        self.status_label.configure(fg=MUTED)


if __name__ == "__main__":
    root = tk.Tk()
    Calculator(root)
    root.mainloop()
