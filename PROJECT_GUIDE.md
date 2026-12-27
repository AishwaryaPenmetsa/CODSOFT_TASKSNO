# Project walkthrough and demonstration checklist

Do one project at a time. Create only fictional tasks and contacts for demonstrations. Run a project, try the examples, then explain its main logic in your own words rather than memorising a script.

## 1 — TaskFlow (To-Do List)
**Purpose:** Create, update, and track tasks.
**Main logic:** A task is a dictionary; tasks are stored in a list. Tkinter captures button clicks. A function matches filters against task properties. JSON keeps tasks when the application closes.
**Test:** Add "Revise Python", due Today. Edit it, search for Python, mark it complete, close and reopen the app. Try blank name and invalid date. Delete a sample task and confirm.
**Say:** "I learned how a list of dictionaries can represent a task list, and why saving after every successful change is important."
**Think:** What changes when `completed` goes from False to True?

## 2 — Calculator
**Purpose:** Enter two numbers and choose addition, subtraction, multiplication or division.
**Main logic:** Convert text to a number, determine the operation, compute and display the result. Error handling protects invalid input.
**Test:** 8 + 2 = 10; 8 − 2 = 6; 8 × 2 = 16; 8 ÷ 2 = 4; 8 ÷ 0 should show an error. Try decimal and non-numeric input.
**Think:** Why must the input be converted from a string before arithmetic? Why check zero for division?

## 3 — Password Generator
**Purpose:** Specify the length and choose the character types, then generate and display a random password.
**Main logic:** The program builds character pools, chooses securely random characters and checks the requested length and settings.
**Test:** Generate length 12 with multiple character types. Check exact length and selected types. Try no type selected and an invalid length. Regenerate; the output will usually differ.
**Think:** Why use a secure random source for passwords instead of a predictable sequence? Never display a real password in a demo.

## 4 — Rock-Paper-Scissors
**Purpose:** Choose rock, paper or scissors against a random computer choice, show both choices and the outcome, and play again.
**Main logic:** Equal choices tie; rock beats scissors, scissors beats paper, paper beats rock. Score counters update after rounds.
**Test:** Play multiple rounds. Verify wins, losses and ties against the rules. Start a fresh game and check the score resets.
**Think:** If user chooses rock and computer chooses paper, which rule applies?

## 5 — Contact Book
**Purpose:** Add, view, search, update and delete contacts with name, phone, email and address.
**Main logic:** Store each contact's fields, find matching names/phone numbers, change the selected record and save locally.
**Test:** Add a fictional contact such as Alex, 0000000000, alex@example.com, Sample Street. Search by name and by part of the phone, edit details, close/reopen, and delete. Confirm the UI doesn't silently accept missing required details.
**Think:** What is the difference between searching, editing and deleting? Why use a unique record identifier?

## Short optional demonstration recording (no private data)
- Introduce yourself and the specific task in one sentence.
- Open the app and show the normal path plus one helpful error message.
- Explain one actual line or function.
- Keep it to roughly 30–60 seconds per project. Save locally unless the submission form requests a specific host.

## Final checklist
- [ ] All five Python files launch and the required functions behave on Windows.
- [ ] Automated tests run successfully on my laptop.
- [ ] I can explain at least one function and one design choice for each project.
- [ ] Personal JSON files and caches are excluded from GitHub.
- [ ] Repository link opens and contains the five task files.
- [ ] I checked the official submission instructions and deadlines.
