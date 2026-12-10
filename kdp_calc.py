"""KDP print/ebook pricing math.

All estimates are planning aids, not quotes from Amazon KDP. Printing cost
figures are typical US paperback estimates and should be rechecked against
KDP's current printing cost table before publishing.
"""

PRINT_ROYALTY_RATE = 0.60

# Estimated US paperback printing costs: base charge + per-page charge.
PRINT_COST_MODELS = {
    "bw": {"base": 2.15, "per_page": 0.015},
    "color": {"base": 3.85, "per_page": 0.07},
}

EBOOK_MIN_70 = 2.99
EBOOK_MAX_70 = 9.99
EBOOK_DELIVERY_PER_MB = 0.15
EBOOK_DELIVERY_MIN = 0.01


def print_cost(page_count, ink="bw"):
    """Estimated printing cost for a paperback."""
    if ink not in PRINT_COST_MODELS:
        raise ValueError(f"unknown ink type: {ink!r}")
    if page_count < 1:
        raise ValueError("page_count must be >= 1")
    model = PRINT_COST_MODELS[ink]
    return model["base"] + model["per_page"] * page_count


def print_royalty(list_price, page_count, ink="bw"):
    """Author earnings and printing cost for a paperback at list price.

    KDP paperback royalty is 60% of list price less printing costs.
    Returns (royalty, printing_cost).
    """
    cost = print_cost(page_count, ink)
    return max(0.0, list_price * PRINT_ROYALTY_RATE - cost), cost


def print_break_even(page_count, ink="bw"):
    """List price at which paperback earnings equal zero."""
    cost = print_cost(page_count, ink)
    return cost / PRINT_ROYALTY_RATE


def ebook_delivery(file_size_mb):
    """Estimated delivery cost deducted under the 70% royalty option."""
    return max(EBOOK_DELIVERY_MIN, file_size_mb * EBOOK_DELIVERY_PER_MB)


def ebook_royalty(price, file_size_mb=0.0, royalty_option=70):
    """Author earnings for an ebook.

    Returns (royalty, delivery_cost). royalty is None when the price is not
    eligible for the requested royalty option.
    """
    delivery = ebook_delivery(file_size_mb)
    if royalty_option == 70:
        if not (EBOOK_MIN_70 <= price <= EBOOK_MAX_70):
            return None, delivery
        return max(0.0, (price - delivery) * 0.70), delivery
    if royalty_option == 35:
        return price * 0.35, delivery
    raise ValueError(f"unknown royalty option: {royalty_option!r}")


def ebook_break_even(file_size_mb=0.0, royalty_option=70):
    """Lowest price with non-negative ebook earnings."""
    delivery = ebook_delivery(file_size_mb)
    if royalty_option == 70:
        return max(EBOOK_MIN_70, delivery)
    if royalty_option == 35:
        return 0.01
    raise ValueError(f"unknown royalty option: {royalty_option!r}")


def money(value):
    """Round to two decimals for display."""
    return round(float(value) + 0.0, 2)
