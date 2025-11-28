"""
Integration tests for RPC server and client models.
Tests complete workflows with real RPC communication.
"""

import time
import pytest
from modules.rpc_server import RPCServer
from modules.rpc_client import RPCClient


def start_rpc_server(db_path=':memory:', port=7000):
    """Start an RPC server on the given port."""
    server = RPCServer(db_path, host='127.0.0.1', port=port)
    server.start()
    time.sleep(0.1)  # Give server time to start
    return server


def test_product_crud_and_stock_via_rpc():
    """Test complete CRUD operations for products via RPC."""
    port = 7001
    server = start_rpc_server(':memory:', port=port)
    rpc = RPCClient(host='127.0.0.1', port=port)

    # Test: Add product
    prod_id = rpc.call('product.add', {
        'name': 'Tomate',
        'quantity': 10,
        'unit': 'kg',
        'cost_per_unit': 1.5,
        'sellable': 1
    })
    assert prod_id is not None, "Product creation failed"

    # Test: Get product by name
    p = rpc.call('product.get_by_name', {'name': 'Tomate'})
    assert p is not None, "Product retrieval by name failed"
    assert p[1] == 'Tomate', "Product name mismatch"

    # Test: Update product
    ok = rpc.call('product.update', {
        'id': p[0],
        'name': 'Tomate Rojo',
        'quantity': 20,
        'unit': 'kg',
        'cost_per_unit': 2.0,
        'sellable': 1
    })
    assert ok, "Product update failed"
    
    # Verify update
    p2 = rpc.call('product.get_by_id', {'id': p[0]})
    assert p2[1] == 'Tomate Rojo', "Updated name not found"
    assert pytest.approx(p2[2]) == 20, "Updated quantity mismatch"

    # Test: Update stock
    rpc.call('product.update_stock', {'id': p[0], 'new_quantity': 15})
    p3 = rpc.call('product.get_by_id', {'id': p[0]})
    assert pytest.approx(p3[2]) == 15, "Stock update failed"

    # Test: Delete product
    assert rpc.call('product.delete', {'id': p[0]}), "Product deletion failed"
    assert rpc.call('product.get_by_id', {'id': p[0]}) is None, "Product still exists after deletion"
    
    server.stop()


def test_product_inventory_management():
    """Test product inventory management via RPC."""
    port = 7004
    server = start_rpc_server(':memory:', port=port)
    rpc = RPCClient(host='127.0.0.1', port=port)

    # Add multiple products
    products = [
        {'name': 'Harina', 'quantity': 100, 'unit': 'kg', 'cost_per_unit': 0.5, 'sellable': 0},
        {'name': 'Azucar', 'quantity': 50, 'unit': 'kg', 'cost_per_unit': 1.2, 'sellable': 0},
        {'name': 'Queso', 'quantity': 30, 'unit': 'kg', 'cost_per_unit': 3.0, 'sellable': 1}
    ]
    
    product_ids = []
    for prod in products:
        pid = rpc.call('product.add', prod)
        assert pid is not None
        product_ids.append(pid)
    
    # Get all products
    all_products = rpc.call('product.get_all')
    assert len(all_products) >= len(products), "Not all products retrieved"
    
    server.stop()


def test_dish_and_ingredients_and_sale_via_rpc():
    """Test complete workflow: create dish with ingredients and register sale."""
    port = 7002
    server = start_rpc_server(':memory:', port=port)
    rpc = RPCClient(host='127.0.0.1', port=port)

    # Add ingredients
    id_p1 = rpc.call('product.add', {
        'name': 'Harina',
        'quantity': 100,
        'unit': 'kg',
        'cost_per_unit': 0.5,
        'sellable': 0
    })
    id_p2 = rpc.call('product.add', {
        'name': 'Queso',
        'quantity': 50,
        'unit': 'kg',
        'cost_per_unit': 3.0,
        'sellable': 1
    })
    assert id_p1 and id_p2, "Product creation failed"

    # Create dish
    dish_id = rpc.call('dish.add_dish', {'name': 'Margarita', 'price': 8.0})
    assert dish_id, "Dish creation failed"

    # Add ingredients to dish
    assert rpc.call('dish.add_ingredient_to_dish', {
        'dish_id': dish_id,
        'product_id': id_p1,
        'quantity_needed': 0.5
    }), "Adding first ingredient failed"
    
    assert rpc.call('dish.add_ingredient_to_dish', {
        'dish_id': dish_id,
        'product_id': id_p2,
        'quantity_needed': 0.2
    }), "Adding second ingredient failed"

    # Get ingredients
    ings = rpc.call('dish.get_ingredients_for_dish', {'dish_id': dish_id})
    assert len(ings) >= 2, "Ingredients not properly added"

    # Register sale
    ingredients_used = [(id_p1, 0.5), (id_p2, 0.2)]
    ok = rpc.call('sale.register', {
        'dish_id': dish_id,
        'name': 'Margarita',
        'quantity': 2,
        'total': 16.0,
        'ingredients_used': ingredients_used,
        'is_product': False
    })
    assert ok, "Sale registration failed"

    # Verify stock was updated
    p1 = rpc.call('product.get_by_id', {'id': id_p1})
    p2 = rpc.call('product.get_by_id', {'id': id_p2})
    assert pytest.approx(p1[2]) == 100 - 0.5 * 2, "Stock not updated for ingredient 1"
    assert pytest.approx(p2[2]) == 50 - 0.2 * 2, "Stock not updated for ingredient 2"
    
    server.stop()


def test_user_creation_and_login_via_rpc():
    """Test user authentication and management via RPC."""
    port = 7003
    server = start_rpc_server(':memory:', port=port)
    rpc = RPCClient(host='127.0.0.1', port=port)

    # Test default users
    assert rpc.call('user.check_login', {
        'username': 'admin',
        'password': 'admin'
    }), "Admin login failed"
    
    assert rpc.call('user.check_login', {
        'username': 'empleado',
        'password': '1234'
    }), "Employee login failed"

    # Create new user
    rpc.call('user.create', {
        'username': 'testuser',
        'password': 'pw',
        'role': 'empleado'
    })
    
    # Test new user login
    assert rpc.call('user.check_login', {
        'username': 'testuser',
        'password': 'pw'
    }), "New user login failed"
    
    server.stop()


def test_unit_management_via_rpc():
    """Test unit (medida) management via RPC."""
    port = 7005
    server = start_rpc_server(':memory:', port=port)
    rpc = RPCClient(host='127.0.0.1', port=port)

    # Add unit
    uid = rpc.call('unit.add', {'name': 'test_unit'})
    assert uid is not None, "Unit creation failed"

    # Get active units
    units = rpc.call('unit.get_active_unit_names')
    assert 'test_unit' in units, "Unit not found in active list"

    # Add product with unit
    pid = rpc.call('product.add', {
        'name': 'prod_test',
        'quantity': 5,
        'unit': 'test_unit',
        'cost_per_unit': 1.2,
        'sellable': 0
    })
    assert pid is not None, "Product with custom unit failed"

    # Get product and verify unit
    prod = rpc.call('product.get_by_name', {'name': 'prod_test'})
    assert prod is not None, "Product not found"
    assert prod[3] == 'test_unit', "Unit mismatch"
    
    server.stop()
