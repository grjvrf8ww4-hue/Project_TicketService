from decimal import Decimal, InvalidOperation


def format_tenge(value):
    try:
        amount = Decimal(value)

    except (
        InvalidOperation,
        TypeError,
        ValueError,
    ):
        return "0 ₸"

    return (
        f"{amount:,.0f}"
        .replace(",", " ")
        + " ₸"
    )


def normalize_phone(phone):
    if not phone:
        return None

    allowed_characters = {
        "+",
    }

    normalized = "".join(
        character
        for character in phone
        if (
            character.isdigit()
            or character in allowed_characters
        )
    )

    return normalized or None