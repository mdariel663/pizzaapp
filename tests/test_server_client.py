"""
Tests for server and client integration.
Validates communication between RPC server and client facades.
"""

import time
from modules.rpc_server import RPCServer
from modules.rpc_client import RPCClient


def start_server_in_thread(db_path, port=6001):
    """Start RPC server on the given port."""
    server = RPCServer(db_path, host='127.0.0.1', port=port)
    server.start()
    time.sleep(0.1)  # Give server time to start
    return server


def test_add_unit_and_product():
    """Test adding unit and product via RPC."""
    port = 6001
    server = start_server_in_thread(':memory:', port=port)

    rpc = RPCClient(host='127.0.0.1', port=port)

    # Add a unit
    uid = rpc.call('unit.add', {'name': 'test_u'})
    assert uid is not None, "Unit creation failed"

    # Get active units
    units = rpc.call('unit.get_active_unit_names')
    assert 'test_u' in units, "Unit not in active list"

    # Add a product using that unit
    pid = rpc.call('product.add', {
        'name': 'prod_test',
        'quantity': 5,
        'unit': 'test_u',
        'cost_per_unit': 1.2,
        'sellable': 0
    })
    assert pid is not None, "Product creation failed"

    # Get product and verify
    prod = rpc.call('product.get_by_name', {'name': 'prod_test'})
    assert prod is not None, "Product not found"
    assert prod[1] == 'prod_test', "Product name mismatch"
    assert prod[3] == 'test_u', "Unit mismatch"

    server.stop()


def test_complete_server_client_workflow():
    """Test complete workflow with server and client."""
    port = 6002
    server = start_server_in_thread(':memory:', port=port)
    rpc = RPCClient(host='127.0.0.1', port=port)

    # Step 1: Add product
    prod_id = rpc.call('product.add', {
        'name': 'Tomate',
        'quantity': 50,
        'unit': 'kg',
        'cost_per_unit': 1.5,
        'sellable': 1
    })
    assert prod_id is not None

    # Step 2: Create dish
    dish_id = rpc.call('dish.add_dish', {'name': 'Pizza', 'price': 10.0})
    assert dish_id is not None

    # Step 3: Add ingredient to dish
    ok = rpc.call('dish.add_ingredient_to_dish', {
        'dish_id': dish_id,
        'product_id': prod_id,
        'quantity_needed': 0.5
    })
    assert ok

    # Step 4: Verify ingredients
    ingredients = rpc.call('dish.get_ingredients_for_dish', {'dish_id': dish_id})
    assert len(ingredients) > 0

    # Step 5: Register sale
    sale_ok = rpc.call('sale.register', {
        'dish_id': dish_id,
        'name': 'Pizza',
        'quantity': 1,
        'total': 10.0,
        'ingredients_used': [(prod_id, 0.5)],
        'is_product': False
    })
    assert sale_ok

    server.stop()


def test_multiple_products_workflow():
    """Test workflow with multiple products."""
    port = 6003
    server = start_server_in_thread(':memory:', port=port)
    rpc = RPCClient(host='127.0.0.1', port=port)

    # Create multiple products
    products = [
        ('Tomate', 100, 'kg', 1.5, 1),
        ('Cebolla', 50, 'kg', 0.8, 1),
        ('Queso', 30, 'kg', 3.0, 1),
        ('Harina', 200, 'kg', 0.5, 0)
    ]

    product_ids = []
    for name, qty, unit, cost, sellable in products:
        pid = rpc.call('product.add', {
            'name': name,
            'quantity': qty,
            'unit': unit,
            'cost_per_unit': cost,
            'sellable': sellable
        })
        assert pid is not None
        product_ids.append(pid)

    # Get all products
    all_prods = rpc.call('product.get_all')
    assert len(all_prods) >= len(products)

    # Update one product stock
    rpc.call('product.update_stock', {
        'id': product_ids[0],
        'new_quantity': 80
    })

    # Verify stock update
    prod = rpc.call('product.get_by_id', {'id': product_ids[0]})
    assert prod[2] == 80

    server.stop()


def test_user_authentication_workflow():
    """Test user authentication via RPC."""
    port = 6004
    server = start_server_in_thread(':memory:', port=port)
    rpc = RPCClient(host='127.0.0.1', port=port)

    # Test login with default credentials
    result = rpc.call('user.check_login', {
        'username': 'admin',
        'password': 'admin'
    })
    assert result is True

    # Test login with wrong password
    result = rpc.call('user.check_login', {
        'username': 'admin',
        'password': 'wrong'
    })
    assert result is False

    # Get role
    role = rpc.call('user.get_role')
    assert role is not None

    server.stop()


def test_sales_tracking_workflow():
    """Test complete sales tracking workflow."""
    port = 6005
    server = start_server_in_thread(':memory:', port=port)
    rpc = RPCClient(host='127.0.0.1', port=port)

    # Create product
    prod_id = rpc.call('product.add', {
        'name': 'Pizza Base',
        'quantity': 100,
        'unit': 'unidad',
        'cost_per_unit': 2.0,
        'sellable': 0
    })

    # Create dish
    dish_id = rpc.call('dish.add_dish', {
        'name': 'Pizza Grande',
        'price': 15.0
    })

    # Add ingredient
    rpc.call('dish.add_ingredient_to_dish', {
        'dish_id': dish_id,
        'product_id': prod_id,
        'quantity_needed': 1
    })

    # Register multiple sales
    for i in range(3):
        ok = rpc.call('sale.register', {
            'dish_id': dish_id,
            'name': 'Pizza Grande',
            'quantity': 1,
            'total': 15.0,
            'ingredients_used': [(prod_id, 1)],
            'is_product': False
        })
        assert ok

    # Get all sales
    sales = rpc.call('sale.get_all')
    assert len(sales) >= 3

    # Verify stock was reduced
    prod = rpc.call('product.get_by_id', {'id': prod_id})
    assert prod[2] == 100 - 3  # 3 pizzas sold

    server.stop()