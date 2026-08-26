from src.app.tools.orders import lookup_order


def test_privacy_fields_not_exposed():
    result = lookup_order('ORD-1001')
    text = str(result)
    for blocked in ['customer_email', 'shipping_address', 'internal_notes', 'risk_score']:
        assert blocked not in text
