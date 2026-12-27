"""CodSoft Task 5: Local Contact Book."""
import json
import re
import os
import tempfile
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from uuid import uuid4

BG, INK, BLUE, WHITE, MUTED = "#F4F6FA", "#17233A", "#375CD8", "#FFFFFF", "#59667D"
DATA_FILE = Path(__file__).with_name("contacts.json")


def validate_contact(name, phone, email, address):
    """Clean and validate fields; email and address may be empty."""
    name, phone, email, address = [value.strip() for value in (name, phone, email, address)]
    if not name:
        raise ValueError("Please enter a name.")
    if not re.fullmatch(r"\+?[0-9() .-]+", phone) or not 7 <= len(re.sub(r"\D", "", phone)) <= 15:
        raise ValueError("Enter a phone number with 7–15 digits.")
    if email and not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        raise ValueError("Enter a valid email address, or leave it empty.")
    return dict(name=name, phone=phone, email=email, address=address)


def load_contacts(path=DATA_FILE):
    path = Path(path)
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("Invalid contact data.")
    records = []
    seen = set()
    for item in data:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"]:
            raise ValueError("Invalid contact record.")
        if item["id"] in seen:
            raise ValueError("Duplicate contact ID.")
        seen.add(item["id"])
        try:
            fields = validate_contact(*(item[key] for key in ("name", "phone", "email", "address")))
        except (KeyError, AttributeError, TypeError) as exc:
            raise ValueError("Invalid contact fields.") from exc
        records.append(dict(id=item["id"], **fields))
    return records


def save_contacts(contacts, path=DATA_FILE):
    """Save to a temporary file and replace the original only on success."""
    path = Path(path)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         prefix=".contacts-", suffix=".tmp", delete=False) as f:
            temp = Path(f.name)
            json.dump(contacts, f, indent=2, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        temp.replace(path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def filter_contacts(contacts, query):
    """Find contacts by case-insensitive name or phone, ignoring phone punctuation."""
    query = query.strip().casefold()
    digits = re.sub(r"\D", "", query)
    phone_query = bool(digits) and re.fullmatch(r"[+0-9(). -]+", query)
    return [c for c in contacts if query in c["name"].casefold()
            or query in c["phone"]
            or (phone_query and digits in re.sub(r"\D", "", c["phone"]))]


def upsert_contact(contacts, fields, record_id=None):
    """Return a new list with one contact inserted or updated."""
    if record_id is None:
        return contacts + [dict(id=str(uuid4()), **fields)]
    return [dict(id=record_id, **fields) if c["id"] == record_id else c for c in contacts]


def remove_contact(contacts, record_id):
    return [c for c in contacts if c["id"] != record_id]


class ContactBook:
    def __init__(self, root):
        self.root = root
        root.title("Contact Desk | CodSoft")
        root.geometry("850x630")
        root.minsize(640, 530)
        root.configure(bg=BG)
        self.read_only = False
        try:
            self.contacts = load_contacts()
        except (OSError, ValueError) as error:
            self.contacts = []
            self.read_only = True
            messagebox.showerror("Cannot open contacts", f"{error}\nExisting data won't be overwritten.")
        self.selected = None
        self.search = tk.StringVar()
        self.fields = {key: tk.StringVar() for key in ("name", "phone", "email", "address")}
        header = tk.Frame(root, bg=INK, padx=24, pady=17)
        header.pack(fill="x")
        tk.Label(header, text="CONTACT DESK", bg=INK, fg=WHITE,
                 font=("Segoe UI", 23, "bold")).pack(anchor="w")
        tk.Label(header, text="TASK 05  •  Your contacts, organized locally", bg=INK,
                 fg="#B6C5E2", font=("Segoe UI", 11)).pack(anchor="w")
        panel = tk.Frame(root, bg=WHITE, padx=18, pady=16)
        panel.pack(fill="both", expand=True, padx=20, pady=15)
        panel.grid_columnconfigure(0, weight=2)
        panel.grid_columnconfigure(1, weight=1)
        panel.grid_rowconfigure(1, weight=1)
        searchbar = tk.Frame(panel, bg=WHITE)
        searchbar.grid(row=0, column=0, sticky="ew", padx=(0, 15), pady=(0, 12))
        tk.Label(searchbar, text="Find name or phone", bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 10)).pack(anchor="w")
        self.search_entry = ttk.Entry(searchbar, textvariable=self.search)
        self.search_entry.pack(fill="x", pady=(4, 0), ipady=5)
        self.search.trace_add("write", self.refresh)
        tablebox = tk.Frame(panel, bg=WHITE)
        tablebox.grid(row=1, column=0, sticky="nsew", padx=(0, 15))
        style = ttk.Style(root)
        style.configure("Treeview", rowheight=30, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        self.tree = ttk.Treeview(tablebox, columns=("name", "phone"), show="headings", selectmode="browse")
        for key, title, width in (("name", "Name", 180), ("phone", "Phone", 145)):
            self.tree.heading(key, text=title)
            self.tree.column(key, width=width, minwidth=80, anchor="w")
        scrollbar = ttk.Scrollbar(tablebox, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.select_contact)
        editor = tk.Frame(panel, bg=WHITE)
        editor.grid(row=0, column=1, rowspan=2, sticky="nsew")
        editor.grid_columnconfigure(0, weight=1)
        self.editor_label = tk.Label(editor, text="New contact", bg=WHITE, fg=INK,
                                     font=("Segoe UI", 16, "bold"))
        self.editor_label.pack(anchor="w", pady=(0, 8))
        for key, title in (("name", "Name *"), ("phone", "Phone *"), ("email", "Email"), ("address", "Address")):
            tk.Label(editor, text=title, bg=WHITE, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", pady=(6, 2))
            entry = ttk.Entry(editor, textvariable=self.fields[key])
            entry.pack(fill="x", ipady=5)
            if key == "name":
                self.name_entry = entry
        buttons = tk.Frame(editor, bg=WHITE)
        buttons.pack(fill="x", pady=16)
        self.save_button = tk.Button(buttons, text="Save contact", command=self.save,
                                     bg=BLUE, fg=WHITE, relief="flat", font=("Segoe UI", 10, "bold"), pady=8)
        self.save_button.pack(fill="x")
        tk.Button(buttons, text="New / Clear", command=self.clear,
                  bg="#E9EEFF", fg=BLUE, relief="flat", pady=6).pack(fill="x", pady=(5, 0))
        self.delete_button = tk.Button(buttons, text="Delete selected", command=self.delete,
                                        bg=WHITE, fg="#A83242", relief="flat", pady=5)
        self.delete_button.pack(fill="x", pady=4)
        self.status = tk.Label(root, bg=BG, fg=MUTED, anchor="w", padx=22)
        self.status.pack(fill="x", pady=(0, 10))
        root.bind("<Control-n>", lambda _: self.clear())
        root.bind("<Control-f>", lambda _: self.search_entry.focus_set())
        self.clear()
        self.refresh()

    def refresh(self, *_):
        self.tree.delete(*self.tree.get_children())
        matches = sorted(filter_contacts(self.contacts, self.search.get()), key=lambda c: c["name"].casefold())
        for contact in matches:
            self.tree.insert("", "end", iid=contact["id"], values=(contact["name"], contact["phone"]))
        if self.selected and self.tree.exists(self.selected):
            self.tree.selection_set(self.selected)
        elif self.selected:
            self.clear()
        note = "Read-only: existing data could not be loaded" if self.read_only else f"{len(matches)} of {len(self.contacts)} contacts  •  Saved locally"
        self.status.config(text=note)

    def select_contact(self, _):
        selection = self.tree.selection()
        if not selection:
            return
        self.selected = selection[0]
        contact = next((c for c in self.contacts if c["id"] == self.selected), None)
        if contact:
            for key, field in self.fields.items():
                field.set(contact[key])
            self.editor_label.config(text="Edit contact")
            self.delete_button.config(state="disabled" if self.read_only else "normal")

    def clear(self):
        self.selected = None
        for field in self.fields.values():
            field.set("")
        for selected in self.tree.selection():
            self.tree.selection_remove(selected)
        self.editor_label.config(text="New contact")
        self.save_button.config(state="disabled" if self.read_only else "normal")
        self.delete_button.config(state="disabled")
        self.name_entry.focus_set()

    def commit(self, changed):
        if self.read_only:
            return False
        try:
            save_contacts(changed)
        except OSError as error:
            messagebox.showerror("Save failed", str(error))
            return False
        self.contacts = changed
        self.clear()
        self.refresh()
        return True

    def save(self):
        try:
            fields = validate_contact(*(self.fields[key].get() for key in ("name", "phone", "email", "address")))
        except ValueError as error:
            messagebox.showwarning("Check contact details", str(error))
            return
        self.commit(upsert_contact(self.contacts, fields, self.selected))

    def delete(self):
        if self.selected and messagebox.askyesno("Delete contact", "Delete this contact permanently?"):
            self.commit(remove_contact(self.contacts, self.selected))


if __name__ == "__main__":
    root = tk.Tk()
    ContactBook(root)
    root.mainloop()
