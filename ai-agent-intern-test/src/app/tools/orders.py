from __future__ import annotations
import json
from typing import Any, Dict

from src.app.config import ORDERS_PATH


def normalize_order_id(order_id: str | None) -> str | None:
    if order_id is None:
        return None
    cleaned = str(order_id).strip().upper().replace(' ', '')
    if not cleaned:
        return None
    if cleaned.startswith('ORDER-'):
        cleaned = 'ORD-' + cleaned[len('ORDER-'):]
    if cleaned.startswith('ORD') and '-' not in cleaned:
        cleaned = 'ORD-' + cleaned[3:]
    if cleaned.startswith('ORD-'):
        suffix = cleaned.replace('ORD-', '', 1)
        if suffix and suffix.isdigit():
            return f'ORD-{suffix}'
    return None


def load_orders() -> Dict[str, Any]:
    with open(ORDERS_PATH, 'r', encoding='utf-8') as fh:
        return json.load(fh)


def lookup_order(order_id: str | None) -> Dict[str, Any]:
    normalized = normalize_order_id(order_id)
    if not normalized:
        return {'status': 'invalid_id', 'message': 'Please provide a valid order ID such as ORD-1007.'}
    orders = load_orders().get('orders', [])
    match = next((order for order in orders if str(order.get('order_id', '')).upper() == normalized), None)
    if match is None:
        return {'status': 'unknown', 'message': f'Unknown order: {normalized} was not found.'}
    safe = {
        'order_id': normalized,
        'status': match.get('status', 'unknown'),
        'last_updated': match.get('last_updated'),
    }
    status = str(safe['status']).lower()
    if status not in {'cancelled', 'returned'} and 'estimated_delivery' in match:
        safe['estimated_delivery'] = match.get('estimated_delivery')
    if status == 'cancelled':
        safe['message'] = f'Order {normalized} was cancelled and no active delivery timeline is available.'
    elif status == 'returned':
        safe['message'] = f'Order {normalized} was returned and no active delivery timeline is available.'
    else:
        safe['message'] = f'Current status for {normalized}: {safe["status"]}.'
    return safe
