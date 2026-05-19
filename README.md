# stash — Your Second Brain CLI

#### Video Demo: [(https://youtu.be/qaldgBsRIxU?si=-hT-RK27n_7FgmRs)]

---

## Description

**stash** is a command-line personal memory tool that solves a problem everyone has: we constantly save quick notes, links, phone numbers, and reminders to ourselves (in WhatsApp, Notes apps, or texts) — and then can't find them later because we don't remember the exact keyword we used.

stash lets you dump anything into it and automatically organizes it into smart categories — links, dates, files, contacts, credentials, shopping items, and ideas. When you need something back, you can search by keyword, filter by category, or browse recent items.

---

## Project Structure

```
project.py       — main application logic
test_project.py  — pytest test suite
memory.json      — auto-created local storage file (gitignore this)
README.md        — this file
```

---

## How to Run

```bash
# Save something
python project.py remember "meeting with Dr. Ali tomorrow at 3pm"
python project.py remember "https://github.com/cs50/cs50.c"
python project.py remember "wifi password is sunny2024" --as credential

# Search / recall
python project.py recall                        # show 10 most recent
python project.py recall "Ali"                  # keyword search
python project.py recall --cat link             # filter by category
python project.py recall "zoom" --cat link      # combined

# Delete
python project.py forget 3

# Stats
python project.py stats

# Help
python project.py help
```

---

## Auto-Detected Categories

| Category     | Emoji | Examples                                   |
|--------------|-------|--------------------------------------------|
| `link`       | 🔗    | URLs, www addresses                        |
| `date`       | 📅    | meetings, deadlines, "tomorrow at 3pm"     |
| `file`       | 📄    | report.pdf, notes.docx                     |
| `contact`    | 📞    | phone numbers, email addresses             |
| `credential` | 🔑    | passwords, OTPs, PINs, wifi codes          |
| `shopping`   | 🛒    | "buy milk", prices, orders                 |
| `idea`       | 💡    | "idea:", plans, "what if we..."            |
| `note`       | 📝    | anything else                              |

---

## Design Choices

**Why JSON over SQLite?**
For a personal CLI tool with hundreds (not millions) of records, a flat JSON file is simpler, human-readable, and requires no setup. You can even open `memory.json` in any text editor to inspect your data.

**Why regex + keyword scoring for categorization?**
A pure regex approach fails for things like "buy milk" (no URL, no date pattern). A pure keyword approach is fragile for URLs. Combining both — pattern matching first, then keyword scoring — gives much better accuracy across different input styles.

**Why reverse-chronological order in recall?**
The most recent thing you saved is almost always what you're looking for. Showing newest-first reduces scrolling.

**Why `--as` for manual tagging?**
Auto-detection is good but not perfect. The `--as` flag lets users override the detected category without changing anything else.

---

## Testing

Run the full test suite with:

```bash
pytest test_project.py -v
```

Tests cover: category detection (all types), item creation, persistence, keyword search, category filtering, combined search, deletion, and output formatting.

---

## Requirements

- Python 3.10+
- No third-party libraries required (uses only `json`, `re`, `sys`, `os`, `datetime`, `pathlib`)

For testing:
```bash
pip install pytest
```
