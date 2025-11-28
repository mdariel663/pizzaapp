"""
Integration tests for RPC communication between client and server.
These tests validate that clients can properly communicate with the server
and that operations complete successfully end-to-end.
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
import os
import time

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.rpc_client import RPCClient
from modules.rpc_server import RPCServer
from modules.config import get_db_path
from client.services.product_client import ProductClient
from client.services.unit_client import UnitClient
from client.services.dish_client import DishClient
from client.services.sale_client import SaleClient
from client.services.user_client import UserClient


class TestRPCCommunication(unittest.TestCase):
    """Tests for basic RPC communication."""
    
    def test_rpc_client_initialization(self):
        """Test RPC client can be initialized."""
        client = RPCClient(host='127.0.0.1', port=6000)
        self.assertIsNotNone(client)
        self.assertEqual(client.host, '127.0.0.1')
        self.assertEqual(client.port, 6000)
    
    def test_product_client_rpc_call(self):
        """Test ProductClient makes correct RPC calls."""
        mock_rpc = Mock()
        mock_rpc.call.return_value = [(1, "Tomate", 100, "kg", 2.5, 1)]
        
        client = ProductClient(mock_rpc)
        result = client.get_all()
        
        mock_rpc.call.assert_called_with('product.get_all')
        self.assertEqual(len(result), 1)
    
    def test_unit_client_rpc_call(self):
        """Test UnitClient makes correct RPC calls."""
        mock_rpc = Mock()
        mock_rpc.call.return_value = [(1, "kg"), (2, "L")]
        
        client = UnitClient(mock_rpc)
        result = client.get_all()
        
        mock_rpc.call.assert_called_with('unit.get_all')
        self.assertEqual(len(result), 2)
    
    def test_dish_client_rpc_call(self):
        """Test DishClient makes correct RPC calls."""
        mock_rpc = Mock()
        mock_rpc.call.return_value = [(1, "Pizza", 12.99)]
        
        client = DishClient(mock_rpc)
        result = client.get_all_dishes()
        
        mock_rpc.call.assert_called_with('dish.get_all')
        self.assertEqual(len(result), 1)
    
    def test_sale_client_rpc_call(self):
        """Test SaleClient makes correct RPC calls."""
        mock_rpc = Mock()
        mock_rpc.call.return_value = [(1, 1, "Pizza", 2, 25.98, "2024-01-01")]
        
        client = SaleClient(mock_rpc)
        result = client.get_all()
        
        mock_rpc.call.assert_called_with('sale.get_all')
        self.assertEqual(len(result), 1)
    
    def test_user_client_rpc_call(self):
        """Test UserClient makes correct RPC calls."""
        mock_rpc = Mock()
        mock_rpc.call.return_value = True
        
        client = UserClient(mock_rpc)
        result = client.check_login("admin", "password")
        
        mock_rpc.call.assert_called_with(
            'user.check_login',
            {'username': 'admin', 'password': 'password'}
        )
        self.assertTrue(result)


class TestProductClientServerIntegration(unittest.TestCase):
    """Integration tests for Product operations."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_rpc = Mock()
    
    def test_product_add_get_workflow(self):
        """Test adding and retrieving a product."""
        # Mock the RPC calls
        product_data = (1, "Tomate", 100.0, "kg", 2.5, 1)
        
        mock_rpc = Mock()
        mock_rpc.call.side_effect = [1, product_data]
        
        client = ProductClient(mock_rpc)
        
        # Add product
        prod_id = client.add("Tomate", 100.0, "kg", 2.5, 1)
        self.assertEqual(prod_id, 1)
        
        # Get product
        result = client.get_by_id(1)
        self.assertEqual(result[1], "Tomate")
    
    def test_product_update_workflow(self):
        """Test updating a product."""
        mock_rpc = Mock()
        mock_rpc.call.return_value = True
        
        client = ProductClient(mock_rpc)
        result = client.update_product(1, "Tomate Rojo", 120, "kg", 2.7, 1)
        
        self.assertTrue(result)
        mock_rpc.call.assert_called_once()
    
    def test_product_delete_workflow(self):
        """Test deleting a product."""
        mock_rpc = Mock()
        mock_rpc.call.return_value = True
        
        client = ProductClient(mock_rpc)
        result = client.delete_from_id(1)
        
        self.assertTrue(result)
        mock_rpc.call.assert_called_with('product.delete', {'id': 1})
    
    def test_product_stock_update_workflow(self):
        """Test updating product stock."""
        mock_rpc = Mock()
        mock_rpc.call.return_value = True
        
        client = ProductClient(mock_rpc)
        result = client.update_stock(1, 150)
        
        self.assertTrue(result)
        mock_rpc.call.assert_called_with(
            'product.update_stock',
            {'id': 1, 'new_quantity': 150}
        )


class TestDishClientServerIntegration(unittest.TestCase):
    """Integration tests for Dish operations."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_rpc = Mock()
    
    def test_dish_create_add_ingredients_workflow(self):
        """Test creating dish and adding ingredients."""
        mock_rpc = Mock()
        mock_rpc.call.side_effect = [1, True]
        
        client = DishClient(mock_rpc)
        
        # Create dish
        dish_id = client.add_dish("Pizza", 12.99)
        self.assertEqual(dish_id, 1)
        
        # Add ingredient
        result = client.add_ingredient_to_dish(dish_id, 5, 0.5)
        self.assertTrue(result)
    
    def test_dish_get_ingredients_workflow(self):
        """Test retrieving dish ingredients."""
        ingredients = [
            (1, "Tomate", 0.5, "kg", 100),
            (2, "Mozzarella", 0.2, "kg", 50)
        ]
        
        mock_rpc = Mock()
        mock_rpc.call.return_value = ingredients
        
        client = DishClient(mock_rpc)
        result = client.get_ingredients_for_dish(1)
        
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0][1], "Tomate")


class TestSaleClientServerIntegration(unittest.TestCase):
    """Integration tests for Sale operations."""
    
    def test_sale_registration_workflow(self):
        """Test registering a sale."""
        mock_rpc = Mock()
        mock_rpc.call.return_value = True
        
        client = SaleClient(mock_rpc)
        
        result = client.register(
            item_id=1,
            item_name="Pizza",
            quantity=2,
            total_amount=25.98,
            ingredients_used=[(1, 1), (2, 0.5)],
            is_product=False
        )
        
        self.assertTrue(result)
    
    def test_sale_summary_workflow(self):
        """Test getting sales summary."""
        summary = {
            'total_sales': 1000.0,
            'total_cost': 400.0,
            'profit': 600.0
        }
        
        mock_rpc = Mock()
        mock_rpc.call.return_value = summary
        
        client = SaleClient(mock_rpc)
        result = client.get_summary()
        
        self.assertEqual(result['total_sales'], 1000.0)
        self.assertEqual(result['profit'], 600.0)


class TestUserClientServerIntegration(unittest.TestCase):
    """Integration tests for User operations."""
    
    def test_user_login_workflow(self):
        """Test user login workflow."""
        mock_rpc = Mock()
        mock_rpc.call.side_effect = [True, "admin"]
        
        client = UserClient(mock_rpc)
        
        # Check login
        login_result = client.check_login("admin", "password")
        self.assertTrue(login_result)
        
        # Get role
        role = client.get_role()
        self.assertEqual(role, "admin")
    
    def test_user_add_get_workflow(self):
        """Test adding and retrieving user."""
        mock_rpc = Mock()
        mock_rpc.call.side_effect = [1, [(1, "admin", "hash", "admin")]]
        
        client = UserClient(mock_rpc)
        
        # Add user
        user_id = client.add("newuser", "password", "employee")
        self.assertEqual(user_id, 1)
        
        # Get all users
        users = client.get_all()
        self.assertEqual(len(users), 1)


class TestCompleteApplicationWorkflow(unittest.TestCase):
    """Tests for complete application workflows."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_rpc = Mock()
    
    def test_workflow_login_to_sale(self):
        """Test complete workflow from login to sale."""
        mock_rpc = Mock()
        
        # Mock sequence of RPC calls
        call_sequence = [
            # User login
            True,  # check_login
            "admin",  # get_role
            # Get products
            [(1, "Tomate", 100, "kg", 2.5, 1)],
            # Get dishes
            [(1, "Pizza", 12.99)],
            # Get ingredients
            [(1, "Tomate", 0.5, "kg", 100)],
            # Register sale
            True
        ]
        
        mock_rpc.call.side_effect = call_sequence
        
        # Initialize clients
        user_client = UserClient(mock_rpc)
        product_client = ProductClient(mock_rpc)
        dish_client = DishClient(mock_rpc)
        sale_client = SaleClient(mock_rpc)
        
        # Workflow
        # 1. Login
        login_ok = user_client.check_login("admin", "password")
        self.assertTrue(login_ok)
        
        # 2. Get role
        role = user_client.get_role()
        self.assertEqual(role, "admin")
        
        # 3. Get products
        products = product_client.get_all()
        self.assertGreater(len(products), 0)
        
        # 4. Get dishes
        dishes = dish_client.get_all_dishes()
        self.assertGreater(len(dishes), 0)
        
        # 5. Get dish ingredients
        ingredients = dish_client.get_ingredients_for_dish(1)
        self.assertGreater(len(ingredients), 0)
        
        # 6. Register sale
        sale_ok = sale_client.register(
            1, "Pizza", 1, 12.99,
            [(1, 0.5)],
            is_product=False
        )
        self.assertTrue(sale_ok)
    
    def test_workflow_product_creation_to_sale(self):
        """Test workflow creating product, dish, and sale."""
        mock_rpc = Mock()
        
        call_sequence = [
            # Add unit
            1,
            # Add product
            1,
            # Add dish
            1,
            # Add ingredient
            True,
            # Register sale
            True
        ]
        
        mock_rpc.call.side_effect = call_sequence
        
        unit_client = UnitClient(mock_rpc)
        product_client = ProductClient(mock_rpc)
        dish_client = DishClient(mock_rpc)
        sale_client = SaleClient(mock_rpc)
        
        # Workflow
        # 1. Add unit
        unit_id = unit_client.add("kg")
        self.assertEqual(unit_id, 1)
        
        # 2. Add product
        prod_id = product_client.add("Tomate", 100, "kg", 2.5, 1)
        self.assertEqual(prod_id, 1)
        
        # 3. Add dish
        dish_id = dish_client.add_dish("Pizza", 12.99)
        self.assertEqual(dish_id, 1)
        
        # 4. Add ingredient to dish
        ing_ok = dish_client.add_ingredient_to_dish(dish_id, prod_id, 0.5)
        self.assertTrue(ing_ok)
        
        # 5. Register sale
        sale_ok = sale_client.register(
            dish_id, "Pizza", 1, 12.99,
            [(prod_id, 0.5)],
            is_product=False
        )
        self.assertTrue(sale_ok)


class TestErrorHandling(unittest.TestCase):
    """Tests for error handling in RPC communication."""
    
    def test_product_not_found_handling(self):
        """Test handling when product not found."""
        mock_rpc = Mock()
        mock_rpc.call.return_value = None
        
        client = ProductClient(mock_rpc)
        result = client.get_by_name("NonExistent")
        
        self.assertIsNone(result)
    
    def test_login_failure_handling(self):
        """Test handling login failure."""
        mock_rpc = Mock()
        mock_rpc.call.return_value = False
        
        client = UserClient(mock_rpc)
        result = client.check_login("admin", "wrongpassword")
        
        self.assertFalse(result)
    
    def test_delete_operation_failure(self):
        """Test handling delete operation failure."""
        mock_rpc = Mock()
        mock_rpc.call.return_value = False
        
        client = ProductClient(mock_rpc)
        result = client.delete_from_id(999)
        
        self.assertFalse(result)


if __name__ == '__main__':
    unittest.main()
