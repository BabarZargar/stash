import sys
import json
import re
from datetime import datetime
from pathlib import Path
import pytz

DATA_FILE = Path("memory.json")

CATEGORIES = {
    "link": {
        "pattern": r"https?://\S+|www\.\S+",
        "emoji": "🔗",
        "keywords": ["http", "www", "link", "url", ".com", ".org", ".net"],
    },
    "date": {
        "pattern": r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2}|"
                   r"(monday|tuesday|wednesday|thursday|friday|saturday|sunday)|"
                   r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*\s+\d{1,2}|"
                   r"(today|tomorrow|tonight|tonight|next week|this week))\b",
        "emoji": "📅",
        "keywords": ["meeting", "call", "appointment", "deadline", "due", "event",
                     "remind", "schedule", "at ", "pm", "am", "tomorrow", "today"],
    },
    "file": {
        "pattern": r"\S+\.(pdf|docx|xlsx|pptx|csv|txt|zip|mp4|mp3|jpg|png)\b",
        "emoji": "📄",
        "keywords": ["file", "pdf", "document", "download", "attachment", "send me", "share"],
    },
    "contact": {
        "pattern": r"\b(\+?\d[\d\s\-]{8,}\d|\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b)",
        "emoji": "📞",
        "keywords": ["phone", "number", "email", "contact", "call", "whatsapp", "reach"],
    },
    "credential": {
        "pattern": r"\b(password|passwd|pwd)\s*[:=\-]\s*\S+|\b(password|pwd|passwd)\s+is\s+\S+|\botp\s*[:=\-]?\s*\d{4,6}\b",
        "emoji": "🔑",
        "keywords": ["password", "otp", "code", "pin", "key", "token", "login",
                     "username", "wifi", "secret"],
    },
    "shopping": {
        "pattern": r"[₹$€£]\s*\d+|\d+\s*(rs|inr|usd)|\bbuy\s+\w+|\border\s+\w+",
        "emoji": "🛒",
        "keywords": ["buy", "order", "purchase", "get ", "pick up", "shop", "price",
                     "cost", "rs", "inr", "$", "₹"],
    },
    "idea": {
        "pattern": r"^idea\s*:|\bwhat\s+if\b|\bwhy\s+not\b",
        "emoji": "💡",
        "keywords": ["idea", "think", "maybe", "what if", "could", "should", "plan",
                     "project", "start", "build", "make"],
    },
}


def load_data() -> list:
    """Load all saved items from the JSON data file."""
    if not DATA_FILE.exists():
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_data(items: list) -> None:
    """Save all items to the JSON data file."""
    with open(DATA_FILE, "w") as f:
        json.dump(items, f, indent=2)


def detect_category(text: str) -> str:
    """Detect the category of a given text using patterns and keywords."""
    text_lower = text.lower()

    for category, rules in CATEGORIES.items():
        if rules["pattern"] and re.search(rules["pattern"], text, re.IGNORECASE):
            return category

    scores = {cat: 0 for cat in CATEGORIES}
    for category, rules in CATEGORIES.items():
        for keyword in rules["keywords"]:
            pattern = rf"\b{re.escape(keyword.strip())}\b"
            if re.search(pattern, text_lower):
                scores[category] += 1

    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "note"


def add_item(text: str, tag: str = None) -> dict:
    """Add a new item to memory, auto-detecting its category."""
    items = load_data()
    category = tag if tag else detect_category(text)
    item = {
        "id": len(items) + 1,
        "text": text,
        "category": category,
        "created_at": datetime.now(pytz.timezone("Asia/Kolkata")).isoformat(),
    }
    items.append(item)
    save_data(items)
    return item


def search_items(query: str = None, category: str = None, limit: int = None) -> list:
    """Search saved items by keyword and/or category."""
    items = load_data()

    if category:
        category = category.lower().rstrip("s")
        items = [i for i in items if i["category"].lower().startswith(category)]

    if query:
        query_lower = query.lower()
        items = [i for i in items if query_lower in i["text"].lower()]

    items = list(reversed(items))

    if limit:
        items = items[:limit]

    return items


def delete_item(item_id: int) -> bool:
    """Delete an item from memory by its ID."""
    items = load_data()
    new_items = [i for i in items if i["id"] != item_id]
    if len(new_items) == len(items):
        return False
    save_data(new_items)
    return True


def format_item(item: dict) -> str:
    """Format a single item for display in the terminal."""
    cat = item["category"]
    emoji = CATEGORIES.get(cat, {}).get("emoji", "📝")
    date = datetime.fromisoformat(item["created_at"]).strftime("%d %b %Y, %I:%M %p")
    return f"  [{item['id']:>3}] {emoji} [{cat.upper()}]  {item['text']}\n        📆 {date}"


def print_items(items: list) -> None:
    """Print a list of items to the terminal."""
    if not items:
        print("  Nothing found.")
        return
    for item in items:
        print(format_item(item))
        print()


def print_stats() -> None:
    """Print a summary of saved items grouped by category."""
    items = load_data()
    if not items:
        print("  No items saved yet.")
        return
    counts = {}
    for item in items:
        counts[item["category"]] = counts.get(item["category"], 0) + 1
    print(f"\n  📊 Total items saved: {len(items)}\n")
    for cat, count in sorted(counts.items(), key=lambda x: -x[1]):
        emoji = CATEGORIES.get(cat, {}).get("emoji", "📝")
        bar = "█" * count
        print(f"  {emoji}  {cat.upper():<12} {bar} ({count})")
    print()


def print_help() -> None:
    """Print usage instructions."""
    print("""
  ╔══════════════════════════════════════════════╗
  ║         🗃️  stash — your second brain         ║
  ╚══════════════════════════════════════════════╝

  USAGE:
    python project.py remember "<text>"          Save something
    python project.py remember "<text>" --as <category>  Save with manual category

    python project.py recall                     Show recent 10 items
    python project.py recall --cat <category>    Filter by category
    python project.py recall "<keyword>"         Search by keyword
    python project.py recall "<kw>" --cat <cat>  Combined search

    python project.py forget <id>                Delete an item by ID
    python project.py stats                      Show category breakdown

  CATEGORIES:
    link · date · file · contact · credential · shopping · idea · note
""")


def main():
    args = sys.argv[1:]

    if not args or args[0] in ("help", "--help", "-h"):
        print_help()
        return

    command = args[0].lower()

    if command == "remember":
        if len(args) < 2:
            print("  ❌  Usage: python project.py remember \"<text>\"")
            return
        text = args[1]
        tag = None
        if "--as" in args:
            idx = args.index("--as")
            if idx + 1 < len(args):
                tag = args[idx + 1].lower()
        item = add_item(text, tag)
        emoji = CATEGORIES.get(item["category"], {}).get("emoji", "📝")
        print(f"\n  ✅  Saved! {emoji} Detected as [{item['category'].upper()}]\n")

    elif command == "recall":
        query = None
        category = None
        if "--cat" in args:
            idx = args.index("--cat")
            if idx + 1 < len(args):
                category = args[idx + 1]
        for arg in args[1:]:
            if not arg.startswith("--") and arg != category:
                query = arg
                break
        items = search_items(query=query, category=category, limit=10 if not query and not category else None)
        print(f"\n  🔍  {len(items)} item(s) found:\n")
        print_items(items)

    elif command == "forget":
        if len(args) < 2 or not args[1].isdigit():
            print("  ❌  Usage: python project.py forget <id>")
            return
        success = delete_item(int(args[1]))
        if success:
            print(f"\n  🗑️   Item #{args[1]} deleted.\n")
        else:
            print(f"\n  ❌  No item found with ID {args[1]}.\n")

    elif command == "stats":
        print_stats()

    else:
        print(f"  ❓  Unknown command: '{command}'. Run `python project.py help` for usage.")


if __name__ == "__main__":
    main()
