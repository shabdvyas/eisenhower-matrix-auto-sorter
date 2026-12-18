"""Eisenhower Matrix Auto-Sorter - stdlib only."""
from dataclasses import dataclass
from datetime import date, timedelta

IMPORTANT_WORDS = {"exam", "deadline", "client", "health", "family", "goal", "project",
                   "admission", "payment", "interview", "study", "business"}
URGENT_WORDS = {"today", "urgent", "asap", "now", "immediately", "overdue", "tonight"}

@dataclass
class Task:
    title: str
    due_in_days: int = 7
    impact: int = 5        # 1-10, user rated
    effort_hours: float = 1.0

    def urgency_score(self):
        score = 10 - min(max(self.due_in_days, 0), 10)
        words = set(self.title.lower().split())
        if words & URGENT_WORDS:
            score += 3
        return min(score, 10)

    def importance_score(self):
        words = set(self.title.lower().replace("-", " ").split())
        bonus = 2 if words & IMPORTANT_WORDS else 0
        return min(self.impact + bonus, 10)

    def quadrant(self):
        u, i = self.urgency_score() >= 6, self.importance_score() >= 6
        if u and i: return "Q1 Do First"
        if i: return "Q2 Schedule"
        if u: return "Q3 Delegate"
        return "Q4 Eliminate"

def sort_tasks(tasks):
    grouped = {"Q1 Do First": [], "Q2 Schedule": [], "Q3 Delegate": [], "Q4 Eliminate": []}
    for t in tasks:
        grouped[t.quadrant()].append(t)
    for q in grouped:
        grouped[q].sort(key=lambda t: -(t.urgency_score() + t.importance_score()))
    return grouped

def focus_plan(tasks, available_hours=6):
    grouped = sort_tasks(tasks)
    plan, used = [], 0.0
    for t in grouped["Q1 Do First"] + grouped["Q2 Schedule"]:
        if used + t.effort_hours <= available_hours:
            plan.append(t); used += t.effort_hours
    return plan, used

def demo():
    tasks = [Task("Submit admission application", 1, 10, 2), Task("Study maths chapter", 3, 9, 2),
             Task("Reply client payment mail today", 0, 8, 0.5), Task("Plan next month project goals", 14, 9, 1.5),
             Task("Book dentist health checkup", 20, 7, 0.3), Task("Answer random group chat urgent", 0, 2, 0.5),
             Task("Reorganise old screenshots", 30, 1, 2), Task("Watch saved reels", 5, 1, 1),
             Task("Prepare interview answers", 4, 9, 3), Task("Pay electricity bill today", 0, 6, 0.2)]
    grouped = sort_tasks(tasks)
    for quadrant, items in grouped.items():
        print(f"\n{quadrant}:")
        for t in items:
            print(f"  {t.title:40s} U={t.urgency_score()} I={t.importance_score()} due in {t.due_in_days}d")
    plan, used = focus_plan(tasks, 6)
    print(f"\nToday focus plan ({used:.1f}h of 6h):")
    for t in plan:
        print(f"  - {t.title} ({t.effort_hours}h)")
    print(f"Delegate/eliminate count: {len(grouped['Q3 Delegate']) + len(grouped['Q4 Eliminate'])} tasks")


# --- Extra utilities (usable when importing this module) ---

def format_inr(amount):
    """Format a number in Indian style, e.g. 1234567 -> Rs12,34,567."""
    sign = "-" if amount < 0 else ""
    whole = str(int(abs(round(amount))))
    if len(whole) <= 3:
        grouped = whole
    else:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        grouped = ",".join(parts + [tail])
    return f"{sign}Rs{grouped}"

def pct(part, whole, decimals=1):
    """Safe percentage helper that never divides by zero."""
    if not whole:
        return 0.0
    return round(part / whole * 100, decimals)

def clamp(value, low, high):
    """Keep a value inside an inclusive range."""
    return max(low, min(high, value))

def bar(value, maximum, width=24):
    """Small ASCII bar for terminal reports."""
    if maximum <= 0:
        return ""
    filled = int(clamp(value / maximum, 0, 1) * width)
    return "#" * filled + "-" * (width - filled)

def validate_positive(**values):
    """Raise ValueError listing any non-positive numeric inputs."""
    bad = [name for name, v in values.items() if isinstance(v, (int, float)) and v < 0]
    if bad:
        raise ValueError("Negative values not allowed: " + ", ".join(bad))
    return True

if __name__ == "__main__":
    demo()
