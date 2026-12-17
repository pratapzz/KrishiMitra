"""My Farming Budget - Persistent SQLite farm expense tracker."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from src.config import DB_PATH
from src.database import get_connection, utc_now_iso
from src.localization import get_message, normalize_lang

EXPENSE_CATEGORIES: tuple[str, ...] = (
    "Seeds",
    "Fertilizers",
    "Irrigation",
    "Labour",
    "Pesticides",
    "Other",
)


def add_expense(
    farm_id: int,
    expense_date: str,
    category: str,
    amount_inr: float,
    description: str = "",
    journey_id: int | None = None,
    db_path: Path = DB_PATH,
) -> dict[str, Any]:
    """Record an actual farm expenditure entry in SQLite."""
    if category not in EXPENSE_CATEGORIES:
        raise ValueError(f"Invalid expense category '{category}'. Choose from {EXPENSE_CATEGORIES}.")
    try:
        amount = float(amount_inr)
    except (TypeError, ValueError) as exc:
        raise ValueError("Expense amount must be a valid number.") from exc
    if amount <= 0:
        raise ValueError("Expense amount must be greater than zero.")

    clean_date = expense_date.strip()
    if not clean_date:
        raise ValueError("Expense date is required.")

    now = utc_now_iso()
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO farm_expenses (
                farm_id, journey_id, expense_date, category, amount_inr, description, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                farm_id,
                journey_id,
                clean_date,
                category,
                round(amount, 2),
                description.strip(),
                now,
            ),
        )
        exp_id = int(cursor.lastrowid)
        row = conn.execute("SELECT * FROM farm_expenses WHERE id = ?", (exp_id,)).fetchone()
        return dict(row)


def list_expenses(farm_id: int, db_path: Path = DB_PATH) -> list[dict[str, Any]]:
    """Return all recorded expenses for a farm, newest first."""
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM farm_expenses WHERE farm_id = ? ORDER BY expense_date DESC, id DESC",
            (farm_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def delete_expense(expense_id: int, db_path: Path = DB_PATH) -> None:
    """Delete an expense entry by ID."""
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM farm_expenses WHERE id = ?", (expense_id,))


def summarize_budget(
    farm_id: int,
    total_budget_inr: float,
    db_path: Path = DB_PATH,
    lang: str = "en",
) -> dict[str, Any]:
    """Compute actual expenditure totals and remaining budget without fabricating income."""
    safe_lang = normalize_lang(lang)
    expenses = list_expenses(farm_id, db_path=db_path)
    by_category: dict[str, float] = {cat: 0.0 for cat in EXPENSE_CATEGORIES}
    for exp in expenses:
        cat = exp["category"]
        by_category[cat] = round(by_category.get(cat, 0.0) + float(exp["amount_inr"]), 2)

    total_spent = round(sum(by_category.values()), 2)
    budget_val = round(max(0.0, float(total_budget_inr or 0.0)), 2)
    remaining = round(budget_val - total_spent, 2)

    return {
        "budget_inr": budget_val,
        "total_spent_inr": total_spent,
        "remaining_inr": remaining,
        "is_over_budget": budget_val > 0 and total_spent > budget_val,
        "expense_count": len(expenses),
        "by_category": by_category,
        "estimate_notice": get_message("BUDGET_ESTIMATE_NOTICE", safe_lang),
    }
