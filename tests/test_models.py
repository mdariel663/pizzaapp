import time
import pytest
from modules.rpc_server import RPCServer
from modules.rpc_client import RPCClient


def start_rpc_server(db_path=':memory:', port=7000):
    server = RPCServer(db_path, host='127.0.0.1', port=port)
    server.start()
    # give server a moment to start
    time.sleep(0.05)
    return server


def test_product_crud_and_stock_via_rpc():
    port = 7001
    start_rpc_server(':memory:', port=port)
    rpc = RPCClient(host='127.0.0.1', port=port)

    # Add product
    prod_id = rpc.call('product.add', {'name': 'Tomate', 'quantity': 10, 'unit': 'kg', 'cost_per_unit': 1.5, 'sellable': 1})
    assert prod_id is not None

    p = rpc.call('product.get_by_name', {'name': 'Tomate'})
    assert p is not None
    assert p[1] == 'Tomate'

    ok = rpc.call('product.update', {'id': p[0], 'name': 'Tomate R', 'quantity': 20, 'unit': 'kg', 'cost_per_unit': 2.0, 'sellable': 1})
    assert ok
    p2 = rpc.call('product.get_by_id', {'id': p[0]})
    assert p2[1] == 'Tomate R'
    assert pytest.approx(p2[2]) == 20

    rpc.call('product.update_stock', {'id': p[0], 'new_quantity': 15})
    p3 = rpc.call('product.get_by_id', {'id': p[0]})
    assert pytest.approx(p3[2]) == 15

    assert rpc.call('product.delete', {'id': p[0]})
    assert rpc.call('product.get_by_id', {'id': p[0]}) is None


def test_dish_and_ingredients_and_sale_via_rpc():
    port = 7002
    start_rpc_server(':memory:', port=port)
    rpc = RPCClient(host='127.0.0.1', port=port)

    id_p1 = rpc.call('product.add', {'name': 'Harina', 'quantity': 100, 'unit': 'kg', 'cost_per_unit': 0.5, 'sellable': 0})
    id_p2 = rpc.call('product.add', {'name': 'Queso', 'quantity': 50, 'unit': 'kg', 'cost_per_unit': 3.0, 'sellable': 1})
    assert id_p1 and id_p2

    dish_id = rpc.call('dish.add_dish', {'name': 'Margarita', 'price': 8.0})
    assert dish_id

    assert rpc.call('dish.add_ingredient_to_dish', {'dish_id': dish_id, 'product_id': id_p1, 'quantity_needed': 0.5})
    assert rpc.call('dish.add_ingredient_to_dish', {'dish_id': dish_id, 'product_id': id_p2, 'quantity_needed': 0.2})

    ings = rpc.call('dish.get_ingredients_for_dish', {'dish_id': dish_id})
    assert len(ings) >= 2

    ingredients_used = [(id_p1, 0.5), (id_p2, 0.2)]
    ok = rpc.call('sale.register', {'dish_id': dish_id, 'name': 'Margarita', 'quantity': 2, 'total': 16.0, 'ingredients_used': ingredients_used, 'is_product': False})
    assert ok

    p1 = rpc.call('product.get_by_id', {'id': id_p1})
    p2 = rpc.call('product.get_by_id', {'id': id_p2})
    assert pytest.approx(p1[2]) == 100 - 0.5 * 2
    assert pytest.approx(p2[2]) == 50 - 0.2 * 2


def test_user_creation_and_login_via_rpc():
    port = 7003
    start_rpc_server(':memory:', port=port)
    rpc = RPCClient(host='127.0.0.1', port=port)

    assert rpc.call('user.check_login', {'username': 'admin', 'password': 'admin'})
    assert rpc.call('user.check_login', {'username': 'empleado', 'password': '1234'})

    rpc.call('user.create', {'username': 'testuser', 'password': 'pw', 'role': 'empleado'})
    assert rpc.call('user.check_login', {'username': 'testuser', 'password': 'pw'})
