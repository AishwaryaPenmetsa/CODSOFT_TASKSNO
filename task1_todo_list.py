"""TaskFlow: a local productivity workspace for the CodSoft internship."""
import json
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from datetime import date, timedelta
from uuid import uuid4
from tempfile import NamedTemporaryFile
import os

DATA_FILE = Path(__file__).with_name("tasks.json")
BG = "#F4F6FA"
WHITE = "#FFFFFF"
SIDE = "#17233A"
SIDE_MUTED = "#9EADC6"
INK = "#17233A"
MUTED = "#59667D"
BORDER = "#E0E6F0"
BLUE = "#375CD8"
LIGHT = "#E9EEFF"
GREEN = "#087F69"
PRIORITIES = {"High": ("#A83242", "#FDECEF"), "Medium": ("#9A5C09", "#FFF1D7"), "Low": ("#2F65A1", "#E8F2FF")}
CATEGORIES = ("Personal", "College", "Career", "Internship", "Other")
FONT = "Segoe UI"


def normalize_task(item):
    return {"id": str(item.get("id") or uuid4()), "name": str(item.get("name", "")).strip(),
            "priority": item.get("priority") if item.get("priority") in PRIORITIES else "Medium",
            "due": str(item.get("due") or ""), "completed": bool(item.get("completed", False)),
            "category": str(item.get("category") or "Personal"), "notes": str(item.get("notes") or "")}


def read_tasks(path=DATA_FILE):
    if not path.exists():
        return []
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list) or not all(isinstance(x, dict) for x in raw):
        raise ValueError("Invalid task file")
    tasks = [normalize_task(x) for x in raw]
    ids = [task["id"] for task in tasks]
    if len(ids) != len(set(ids)) or any(not task["name"] for task in tasks):
        raise ValueError("Duplicate task IDs or missing task names")
    return tasks


def write_tasks(tasks, path=DATA_FILE):
    # Write to a temporary file before replacing the saved data. A failed save
    # must never leave a partially written tasks.json behind.
    temp = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                prefix=".tasks-", suffix=".tmp", delete=False) as handle:
            temp = Path(handle.name)
            json.dump(tasks, handle, indent=2, ensure_ascii=False)
            handle.flush()
            os.fsync(handle.fileno())
        temp.replace(path)
    finally:
        if temp is not None and temp.exists():
            temp.unlink()


def due_date(task):
    try:
        return date.fromisoformat(task["due"])
    except (ValueError, TypeError):
        return None


def is_overdue(task):
    due = due_date(task)
    return not task["completed"] and due is not None and due < date.today()


def matches(task, view, search=""):
    due = due_date(task)
    today = date.today()
    if view == "Today" and (task["completed"] or due != today):
        return False
    if view == "Upcoming" and (task["completed"] or due is None or due <= today):
        return False
    if view == "Overdue" and not is_overdue(task):
        return False
    if view == "Completed" and not task["completed"]:
        return False
    if view == "Pending" and task["completed"]:
        return False
    if view.startswith("category:") and task["category"] != view.split(":", 1)[1]:
        return False
    return search.casefold() in " ".join([task["name"], task["category"], task["notes"], task["priority"]]).casefold()


def label(parent, text="", size=11, color=INK, bg=WHITE, bold=False, **kw):
    return tk.Label(parent, text=text, font=(FONT, size, "bold" if bold else "normal"),
                    fg=color, bg=bg, **kw)


def button(parent, text, command, bg=BLUE, fg=WHITE, **kw):
    opts = dict(text=text, command=command, bg=bg, fg=fg,
                activebackground=bg, activeforeground=fg, font=(FONT, 10, "bold"),
                relief="flat", bd=0, padx=14, pady=9, cursor="hand2")
    opts.update(kw)
    return tk.Button(parent, **opts)


class TaskFlow:
    def __init__(self, root):
        self.root = root
        root.title("TaskFlow — Personal Planner")
        root.geometry("1080x720")
        root.minsize(800, 570)
        root.configure(bg=BG)
        self.read_only = False
        try:
            self.tasks = read_tasks()
        except (OSError, ValueError, TypeError):
            self.tasks = []
            self.read_only = True
            messagebox.showerror("Cannot load tasks",
                "Your existing tasks.json could not be read. It will not be overwritten. "
                "Restore or rename it, then reopen TaskFlow.")
        self.view = "All Tasks"
        self.search = tk.StringVar()
        self.sort = tk.StringVar(value="Due date")
        self.nav_buttons = {}
        self.setup_styles()
        self.build()
        self.search.trace_add("write", lambda *_: self.refresh())
        self.root.bind("<Control-n>", lambda _: self.editor())
        self.root.bind("<Control-f>", lambda _: self.search_input.focus_set())
        self.refresh()

    def setup_styles(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TCombobox", padding=7, foreground=INK, fieldbackground=WHITE,
                        background=WHITE, bordercolor=BORDER, arrowcolor=MUTED)
        style.map("TCombobox", fieldbackground=[("readonly", WHITE)], foreground=[("readonly", INK)])
        style.configure("Vertical.TScrollbar", background=BORDER, troughcolor=BG,
                        bordercolor=BG, arrowcolor=MUTED)
        style.configure("Completion.Horizontal.TProgressbar", background=BLUE, troughcolor=LIGHT,
                        bordercolor=LIGHT, lightcolor=BLUE, darkcolor=BLUE, thickness=9)

    def build(self):
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)
        sidebar = tk.Frame(self.root, bg=SIDE, width=216)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        brand = tk.Frame(sidebar, bg=SIDE)
        brand.pack(fill="x", padx=18, pady=(18, 15))
        label(brand, "TaskFlow", 22, WHITE, SIDE, True).pack(anchor="w")
        label(brand, "PERSONAL PLANNER", 9, SIDE_MUTED, SIDE).pack(anchor="w", pady=(3, 0))
        label(sidebar, "WORKSPACE", 9, SIDE_MUTED, SIDE, True).pack(anchor="w", padx=19, pady=(0, 7))
        for view in ("All Tasks", "Today", "Upcoming", "Overdue", "Pending", "Completed"):
            self.nav(sidebar, view, view)
        label(sidebar, "CATEGORIES", 9, SIDE_MUTED, SIDE, True).pack(anchor="w", padx=19, pady=(15, 5))
        for cat in CATEGORIES:
            self.nav(sidebar, cat, "category:" + cat)
        footer = tk.Frame(sidebar, bg=SIDE)
        footer.pack(side="bottom", fill="x", padx=18, pady=8)
        label(footer, "Penmetsa Aishwarya", 10, WHITE, SIDE, True).pack(anchor="w")
        label(footer, "CodSoft · Python internship", 8, SIDE_MUTED, SIDE).pack(anchor="w", pady=(3, 0))

        main = tk.Frame(self.root, bg=BG)
        main.grid(row=0, column=1, sticky="nsew")
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(4, weight=1)

        heading = tk.Frame(main, bg=BG)
        heading.grid(row=0, column=0, sticky="ew", padx=26, pady=(22, 14))
        self.heading = label(heading, "All Tasks", 25, INK, BG, True)
        self.heading.pack(side="left")
        button(heading, "+  New task", self.editor, padx=20, pady=11).pack(side="right")

        summary = tk.Frame(main, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        summary.grid(row=1, column=0, sticky="ew", padx=26, pady=(0, 16))
        for i in range(3):
            summary.grid_columnconfigure(i, weight=1)
        self.total = self.metric(summary, 0, "Total tasks", INK)
        self.pending = self.metric(summary, 1, "Pending", "#9A5C09")
        self.done = self.metric(summary, 2, "Completed", GREEN)
        progress = tk.Frame(summary, bg=WHITE)
        progress.grid(row=1, column=0, columnspan=3, sticky="ew", padx=18, pady=(0, 15))
        self.progress_text = label(progress, "", 10, MUTED)
        self.progress_text.pack(anchor="w", pady=(0, 5))
        self.progress = ttk.Progressbar(progress, maximum=100, style="Completion.Horizontal.TProgressbar")
        self.progress.pack(fill="x")

        toolbar = tk.Frame(main, bg=BG)
        toolbar.grid(row=2, column=0, sticky="ew", padx=26, pady=(0, 11))
        label(toolbar, "Search", 10, MUTED, BG, True).pack(side="left", padx=(0, 8))
        search = tk.Entry(toolbar, textvariable=self.search, bg=WHITE, fg=INK,
            insertbackground=INK, font=(FONT, 11), relief="flat", highlightthickness=1,
            highlightbackground=BORDER, highlightcolor=BLUE)
        search.pack(side="left", fill="x", expand=True, ipady=9)
        self.search_input = search
        button(toolbar, "Clear", lambda: self.search.set(""), bg=WHITE, fg=BLUE,
               padx=8, pady=7).pack(side="left", padx=(5, 0))
        label(toolbar, "Sort by", 10, MUTED, BG).pack(side="left", padx=(15, 6))
        combobox = ttk.Combobox(toolbar, textvariable=self.sort,
            values=["Due date", "Priority", "Name", "Newest"], state="readonly", width=11)
        combobox.pack(side="left")
        combobox.bind("<<ComboboxSelected>>", lambda _: self.refresh())

        self.count_label = label(main, "", 10, MUTED, BG)
        self.count_label.grid(row=3, column=0, sticky="w", padx=27, pady=(0, 7))

        scroll = tk.Frame(main, bg=BG)
        scroll.grid(row=4, column=0, sticky="nsew", padx=(26, 20), pady=(0, 12))
        self.canvas = tk.Canvas(scroll, highlightthickness=0, bg=BG)
        bar = ttk.Scrollbar(scroll, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.list_frame = tk.Frame(self.canvas, bg=BG)
        self.canvas_window = self.canvas.create_window((0, 0), window=self.list_frame, anchor="nw")
        self.list_frame.bind("<Configure>", lambda _: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(self.canvas_window, width=e.width))
        self.root.bind_all("<MouseWheel>", self.wheel, add="+")
        self.root.bind_all("<Button-4>", self.wheel, add="+")
        self.root.bind_all("<Button-5>", self.wheel, add="+")
        self.status = label(main, "Read-only: task file could not be loaded" if self.read_only
                            else "Tasks saved locally · Ctrl+N: new task · Ctrl+F: search", 9, MUTED, BG)
        self.status.grid(row=5, column=0, sticky="w", padx=26, pady=(0, 12))

    def wheel(self, event):
        widget = event.widget
        while widget is not None:
            if widget is self.canvas:
                delta = getattr(event, "delta", 0)
                direction = -1 if delta > 0 or getattr(event, "num", 0) == 4 else 1
                self.canvas.yview_scroll(direction, "units")
                return
            widget = getattr(widget, "master", None)

    def metric(self, parent, column, title, color):
        frame = tk.Frame(parent, bg=WHITE)
        frame.grid(row=0, column=column, sticky="ew", padx=18, pady=14)
        label(frame, title, 10, MUTED).pack(anchor="w")
        value = label(frame, "0", 23, color, bold=True)
        value.pack(anchor="w")
        return value

    def nav(self, parent, title, key):
        btn = button(parent, title, lambda: self.navigate(key), bg=SIDE, fg=SIDE_MUTED,
                     anchor="w", padx=13, pady=4, font=(FONT, 10))
        btn.pack(fill="x", padx=12, pady=1)
        self.nav_buttons[key] = (btn, title)

    def navigate(self, view):
        self.view = view
        self.search.set("")
        self.refresh()

    def commit(self, updated, status):
        if self.read_only:
            messagebox.showerror("Read-only", "Restore the task file before making changes.")
            return False
        try:
            write_tasks(updated)
        except OSError as error:
            messagebox.showerror("Save failed", str(error))
            return False
        self.tasks = updated
        self.status.configure(text=status)
        self.refresh()
        return True

    def refresh(self):
        total = len(self.tasks)
        completed = sum(t["completed"] for t in self.tasks)
        self.total.configure(text=str(total))
        self.pending.configure(text=str(total - completed))
        self.done.configure(text=str(completed))
        percentage = round(100 * completed / total) if total else 0
        self.progress.configure(value=percentage)
        self.progress_text.configure(text=f"{percentage}% complete  ·  {completed} of {total} tasks")
        self.heading.configure(text=self.view.split(":", 1)[-1])
        for key, (btn, title) in self.nav_buttons.items():
            count = sum(matches(t, key) for t in self.tasks)
            active = key == self.view
            btn.configure(text=f"{title}   {count}", bg="#304265" if active else SIDE,
                          fg=WHITE if active else SIDE_MUTED,
                          activebackground="#304265" if active else SIDE)
        visible = [t for t in self.tasks if matches(t, self.view, self.search.get())]
        mode = self.sort.get()
        if mode == "Name":
            visible.sort(key=lambda t: t["name"].casefold())
        elif mode == "Priority":
            visible.sort(key=lambda t: (list(PRIORITIES).index(t["priority"]), due_date(t) or date.max))
        elif mode == "Due date":
            visible.sort(key=lambda t: (t["completed"], due_date(t) or date.max))
        else:
            visible.reverse()
        self.count_label.configure(text=f"{len(visible)} {'task' if len(visible) == 1 else 'tasks'}")
        for child in self.list_frame.winfo_children():
            child.destroy()
        if not visible:
            empty = tk.Frame(self.list_frame, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
            empty.pack(fill="x", pady=6)
            label(empty, "No tasks here yet", 16, INK, WHITE, True).pack(pady=(30, 5))
            label(empty, "Try another filter or add a new task.", 11, MUTED).pack(pady=(0, 15))
            button(empty, "+ New task", self.editor).pack(pady=(0, 25))
        for task in visible:
            self.task_card(task)
        self.canvas.yview_moveto(0)

    def task_card(self, task):
        row = tk.Frame(self.list_frame, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        row.pack(fill="x", pady=(0, 8))
        row.grid_columnconfigure(1, weight=1)
        checked = task["completed"]
        button(row, "✓" if checked else "○", lambda: self.toggle(task["id"]),
               bg="#E5F5EF" if checked else LIGHT, fg=GREEN if checked else BLUE,
               font=(FONT, 16, "bold"), padx=9, pady=2, width=2).grid(row=0, column=0, padx=13, pady=12, sticky="n")
        body = tk.Frame(row, bg=WHITE)
        body.grid(row=0, column=1, sticky="ew", pady=12)
        title = label(body, task["name"], 12, MUTED if checked else INK, WHITE, True, anchor="w", justify="left")
        title.pack(fill="x", anchor="w")
        body.bind("<Configure>", lambda e: title.configure(wraplength=max(80, e.width - 4)))
        due = due_date(task)
        due_text = "No due date" if due is None else due.strftime("%d %b %Y")
        if due == date.today():
            due_text = "Today"
        if is_overdue(task):
            due_text = "Overdue · " + due.strftime("%d %b")
        label(body, f"{task['category']}  •  {due_text}", 9,
              "#A83242" if is_overdue(task) else MUTED, WHITE, anchor="w").pack(anchor="w", pady=(4, 0))
        if task["notes"]:
            preview = task["notes"].replace("\n", " ")
            label(body, preview[:80] + ("…" if len(preview) > 80 else ""), 9, MUTED,
                  WHITE, anchor="w").pack(anchor="w", pady=(4, 0))
        color, background = PRIORITIES[task["priority"]]
        label(row, task["priority"], 9, color, background, True, padx=9, pady=5).grid(row=0, column=2, padx=7, pady=12)
        button(row, "Edit", lambda: self.editor(task), bg=WHITE, fg=BLUE, padx=8, pady=5).grid(row=0, column=3, padx=(2, 0))
        button(row, "Delete", lambda: self.delete(task), bg=WHITE, fg="#A83242", padx=8, pady=5).grid(row=0, column=4, padx=(0, 8))

    def toggle(self, task_id):
        updated = [dict(t, completed=not t["completed"]) if t["id"] == task_id else t for t in self.tasks]
        self.commit(updated, "Task status updated · Saved")

    def delete(self, task):
        if messagebox.askyesno("Delete task", f"Delete {task['name']}?", parent=self.root):
            self.commit([t for t in self.tasks if t["id"] != task["id"]], "Task deleted · Saved")

    def editor(self, task=None):
        if self.read_only:
            messagebox.showerror("Read-only", "Restore the task file before making changes.", parent=self.root)
            return
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit task" if task else "New task")
        dialog.configure(bg=WHITE)
        dialog.transient(self.root)
        dialog.resizable(False, False)
        dialog.grab_set()
        values = task or {"name": "", "category": self.view.split(":", 1)[1] if self.view.startswith("category:") else "Personal",
                          "priority": "Medium", "due": "", "notes": "", "completed": False}
        name = tk.StringVar(value=values["name"])
        category = tk.StringVar(value=values["category"])
        priority = tk.StringVar(value=values["priority"])
        due = tk.StringVar(value=values["due"])
        done = tk.BooleanVar(value=values["completed"])
        content = tk.Frame(dialog, bg=WHITE, padx=20, pady=12)
        content.pack(fill="both", expand=True)
        label(content, "Edit task" if task else "Create a task", 22, INK, WHITE, True).pack(anchor="w", pady=(0, 8))

        def field_title(text):
            label(content, text, 10, INK, WHITE, True).pack(anchor="w", pady=(6, 3))

        def entry(var):
            e = tk.Entry(content, textvariable=var, font=(FONT, 11), fg=INK, bg=BG,
                         relief="flat", highlightthickness=1, highlightbackground=BORDER, highlightcolor=BLUE,
                         insertbackground=INK, width=43)
            e.pack(fill="x", ipady=5)
            return e

        field_title("Task name")
        title_input = entry(name)
        field_title("Category")
        ttk.Combobox(content, textvariable=category, values=CATEGORIES, state="readonly").pack(fill="x")
        field_title("Priority")
        ttk.Combobox(content, textvariable=priority, values=list(PRIORITIES), state="readonly").pack(fill="x")
        field_title("Due date (optional, YYYY-MM-DD)")
        entry(due)
        shortcuts = tk.Frame(content, bg=WHITE)
        shortcuts.pack(fill="x", pady=(5, 0))
        for text, offset in (("Today", 0), ("Tomorrow", 1)):
            button(shortcuts, text, lambda n=offset: due.set((date.today() + timedelta(days=n)).isoformat()),
                   bg=LIGHT, fg=BLUE, padx=10, pady=4).pack(side="left", padx=(0, 5))
        button(shortcuts, "Clear date", lambda: due.set(""), bg=BG, fg=MUTED, pady=4).pack(side="left")
        field_title("Notes (optional)")
        notes = tk.Text(content, height=3, font=(FONT, 11), bg=BG, fg=INK, relief="flat",
                        highlightthickness=1, highlightbackground=BORDER, insertbackground=INK, wrap="word")
        notes.pack(fill="x")
        notes.insert("1.0", values["notes"])
        tk.Checkbutton(content, text="Completed", variable=done, bg=WHITE, fg=INK,
                       activebackground=WHITE, selectcolor=WHITE, font=(FONT, 10)).pack(anchor="w", pady=8)

        def save():
            if not name.get().strip():
                messagebox.showwarning("Task name required", "Enter a task name.", parent=dialog)
                title_input.focus_set()
                return
            entered_date = due.get().strip()
            if entered_date:
                try:
                    if date.fromisoformat(entered_date).isoformat() != entered_date:
                        raise ValueError
                except ValueError:
                    messagebox.showwarning("Invalid date", "Use YYYY-MM-DD.", parent=dialog)
                    return
            item = {"id": task["id"] if task else str(uuid4()), "name": name.get().strip(),
                    "category": category.get(), "priority": priority.get(), "due": entered_date,
                    "notes": notes.get("1.0", "end-1c").strip(), "completed": done.get()}
            updated = [item if t["id"] == item["id"] else t for t in self.tasks] if task else self.tasks + [item]
            if self.commit(updated, "Task updated · Saved" if task else "Task added · Saved"):
                if not matches(item, self.view, self.search.get()):
                    self.navigate("All Tasks")
                dialog.destroy()

        actions = tk.Frame(content, bg=WHITE)
        actions.pack(fill="x", pady=(6, 0))
        button(actions, "Save task", save, padx=22).pack(side="right")
        button(actions, "Cancel", dialog.destroy, bg=BG, fg=MUTED).pack(side="right", padx=8)
        dialog.bind("<Escape>", lambda _: dialog.destroy())
        title_input.bind("<Return>", lambda _: save())
        dialog.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - dialog.winfo_reqwidth()) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - dialog.winfo_reqheight()) // 2
        dialog.geometry(f"+{max(0, x)}+{max(0, y)}")
        title_input.focus_set()


if __name__ == "__main__":
    root = tk.Tk()
    TaskFlow(root)
    root.mainloop()
