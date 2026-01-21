from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional, Tuple, Union

from flask import Flask, jsonify, request

app = Flask(__name__)


JsonDict = Dict[str, Any]


@dataclass(frozen=True)
class InvoiceRequest:
    subtotal: float
    tax_rate: float
    discount: float
    quantity: int


def _json_error(message: str, *, status_code: int = 400, details: Optional[JsonDict] = None):
    payload: JsonDict = {"error": message}
    if details:
        payload["details"] = details
    return jsonify(payload), status_code


def _get_json() -> JsonDict:
    data = request.get_json(silent=True)
    if data is None:
        raise ValueError("Request body must be valid JSON.")
    if not isinstance(data, dict):
        raise TypeError("JSON body must be an object.")
    return data


def _parse_float(value: Any, field: str) -> float:
    if value is None:
        raise ValueError(f"Missing required field '{field}'.")
    if isinstance(value, bool):
        raise TypeError(f"Field '{field}' must be a number.")
    try:
        f = float(value)
    except (TypeError, ValueError) as e:
        raise TypeError(f"Field '{field}' must be a number.") from e
    if f != f:  # NaN
        raise ValueError(f"Field '{field}' must not be NaN.")
    return f


def _parse_int(value: Any, field: str) -> int:
    if value is None:
        raise ValueError(f"Missing required field '{field}'.")
    if isinstance(value, bool):
        raise TypeError(f"Field '{field}' must be an integer.")
    try:
        i = int(value)
    except (TypeError, ValueError) as e:
        raise TypeError(f"Field '{field}' must be an integer.") from e
    return i


def _parse_invoice_request(data: JsonDict) -> InvoiceRequest:
    subtotal = _parse_float(data.get("subtotal"), "subtotal")
    tax_rate = _parse_float(data.get("tax_rate", 0.0), "tax_rate")
    discount = _parse_float(data.get("discount", 0.0), "discount")
    quantity = _parse_int(data.get("quantity", 1), "quantity")

    if quantity < 0:
        raise ValueError("Field 'quantity' must be >= 0.")
    if subtotal < 0:
        raise ValueError("Field 'subtotal' must be >= 0.")
    if tax_rate < 0:
        raise ValueError("Field 'tax_rate' must be >= 0.")
    if discount < 0:
        raise ValueError("Field 'discount' must be >= 0.")

    return InvoiceRequest(subtotal=subtotal, tax_rate=tax_rate, discount=discount, quantity=quantity)


@app.get("/health")
def health() -> Tuple[Any, int]:
    return jsonify({"status": "ok"}), 200


@app.post("/inventory/check")
def inventory_check() -> Tuple[Any, int]:
    try:
        item = request.args.get("item", type=str)
        if item is None or not item.strip():
            return _json_error("Query parameter 'item' is required.", details={"param": "item"})
        # Placeholder inventory logic; always returns "unknown" for robustness.
        return jsonify({"item": item, "available": None, "status": "unknown"}), 200
    except (ValueError, TypeError) as e:
        return _json_error(str(e))
    except Exception:
        return _json_error("Invalid request.")


@app.post("/billing/invoice")
def billing_invoice() -> Tuple[Any, int]:
    """
    Expected JSON body:
      {
        "subtotal": number,          # required
        "tax_rate": number,          # optional, default 0
        "discount": number,          # optional, default 0
        "quantity": integer          # optional, default 1
      }

    Returns:
      {
        "subtotal": ...,
        "tax": ...,
        "discount": ...,
        "total": ...,
        "quantity": ...,
        "unit_price": ...            # guarded against division by zero
      }
    """
    try:
        data = _get_json()
        inv = _parse_invoice_request(data)

        taxable_amount = max(inv.subtotal - inv.discount, 0.0)
        tax = taxable_amount * inv.tax_rate
        total = taxable_amount + tax

        # Root-cause fix: guard against zero denominator.
        if inv.quantity == 0:
            unit_price: Optional[float] = None
        else:
            unit_price = total / inv.quantity

        return (
            jsonify(
                {
                    "subtotal": inv.subtotal,
                    "tax_rate": inv.tax_rate,
                    "discount": inv.discount,
                    "tax": tax,
                    "total": total,
                    "quantity": inv.quantity,
                    "unit_price": unit_price,
                }
            ),
            200,
        )

    except ZeroDivisionError:
        # Defensive: should not happen due to guard, but keep specific handling.
        return _json_error("Quantity must be non-zero to compute unit price.", details={"field": "quantity"})
    except (ValueError, TypeError) as e:
        return _json_error(str(e))
    except Exception:
        return _json_error("Invalid request.")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)