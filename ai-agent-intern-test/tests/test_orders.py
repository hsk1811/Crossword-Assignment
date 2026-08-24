from src.app.tools.orders import lookup_order, normalize_order_id


def test_normalize_order_id():
    assert normalize_order_id(' ord-1007 ') == 'ORD-1007'
    assert normalize_order_id('ord1007') == 'ORD-1007'


def test_lookup_known_order():
    result = lookup_order('ORD-1007')
    assert result['status'] == 'shipped'
    assert 'estimated_delivery' in result
    assert 'customer_email' not in str(result)


def test_lookup_cancelled_order_has_no_estimate():
    result = lookup_order('ORD-2002')
    assert result['status'] == 'cancelled'
    assert 'estimated_delivery' not in result


def test_unknown_order():
    result = lookup_order('ORD-9000')
    assert result['status'] == 'unknown'
    assert 'unknown' in result['message'].lower()
    assert 'not found' in result['message'].lower()
