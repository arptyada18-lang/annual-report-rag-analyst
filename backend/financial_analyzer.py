
from typing import Optional


def safe_divide(numerator, denominator):
    """Return None when a ratio cannot be calculated."""

    if numerator is None or denominator is None:
        return None

    if denominator == 0:
        return None

    return numerator / denominator


def calculate_financial_ratios(data):
    """
    Calculate financial ratios from verified
    financial statement figures.

    All monetary values must use the same currency
    and unit, for example INR crore.
    """

    required_fields = [
        "current_assets",
        "current_liabilities",
        "inventory",
        "total_debt",
        "total_equity",
        "revenue",
        "gross_profit",
        "net_profit",
        "average_equity",
        "average_assets"
    ]

    missing = [
        field for field in required_fields
        if field not in data or data[field] is None
    ]

    if missing:
        raise ValueError(
            "Missing financial figures: "
            + ", ".join(missing)
        )

    values = {}

    for field in required_fields:

        value = data[field]

        if isinstance(value, bool) or not isinstance(
            value, (int, float)
        ):
            raise ValueError(
                f"{field} must be a numeric value."
            )

        values[field] = float(value)

        if not (
            values[field] == values[field]
            and abs(values[field]) != float("inf")
        ):
            raise ValueError(
                f"{field} must be a finite number."
            )

    # Balance sheet figures cannot be negative.
    non_negative_fields = [
        "current_assets",
        "current_liabilities",
        "inventory",
        "total_debt",
        "total_equity",
        "revenue",
        "average_equity",
        "average_assets"
    ]

    for field in non_negative_fields:

        if values[field] < 0:
            raise ValueError(
                f"{field} cannot be negative."
            )

    if values["inventory"] > values["current_assets"]:
        raise ValueError(
            "Inventory cannot exceed current assets."
        )

    # Calculate ratios.
    current_ratio = safe_divide(
        values["current_assets"],
        values["current_liabilities"]
    )

    quick_assets = (
        values["current_assets"]
        - values["inventory"]
    )

    quick_ratio = safe_divide(
        quick_assets,
        values["current_liabilities"]
    )

    debt_equity = safe_divide(
        values["total_debt"],
        values["total_equity"]
    )

    gross_margin = safe_divide(
        values["gross_profit"],
        values["revenue"]
    )

    net_margin = safe_divide(
        values["net_profit"],
        values["revenue"]
    )

    roe = safe_divide(
        values["net_profit"],
        values["average_equity"]
    )

    roa = safe_divide(
        values["net_profit"],
        values["average_assets"]
    )

    return {
        "current_ratio": current_ratio,
        "quick_ratio": quick_ratio,
        "debt_to_equity": debt_equity,
        "gross_profit_margin": (
            gross_margin * 100
            if gross_margin is not None else None
        ),
        "net_profit_margin": (
            net_margin * 100
            if net_margin is not None else None
        ),
        "return_on_equity": (
            roe * 100 if roe is not None else None
        ),
        "return_on_assets": (
            roa * 100 if roa is not None else None
        )
    }


def format_ratio(value, percentage=False):
    """Format calculated ratios for dashboard display."""

    if value is None:
        return "N/A"

    if percentage:
        return f"{value:.2f}%"

    return f"{value:.2f}"
  
