"""Tests for Client-side service facades (RPC clients)."""

import unittest
from unittest.mock import Mock
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from client.services.product_client import ProductClient
from client.services.unit_client import UnitClient
from client.services.dish_client import DishClient
from client.services.sale_client import SaleClient
from client.services.user_client import UserClient


class TestProductClient(unittest.TestCase):
    """Tests for ProductClient."""
    
    def setUp(self):
        self.mock_rpc = Mock()
        self.client = ProductClient(self.mock_rpc)
    
    def test_add_product(self):
        """Test adding a product."""
        self.mock_rpc.call.return_value = 1
        result = self.client.add("Tomate", 100, "kg", 2.5, sellable=1)
        self.assertEqual(result, 1)
    
    def test_get_all_products(self):
        """Test getting all products."""
        expected = [(1, "Tomate", 100, "kg", 2.5, 1)]
        self.mock_rpc.call.return_value = expected
        result = self.client.get_all()
        self.assertEqual(result, expected)
    
    def test_get_by_name(self):
        """Test getting product by name."""
        expected = (1, "Tomate", 100, "kg", 2.5, 1)
        self.mock_rpc.call.return_value = expected
        result = self.client.get_by_name("Tomate")
        self.assertEqual(result, expected)
    
    def test_update_product(self):
        """Test updating a product."""
        self.mock_rpc.call.return_value = True
        result = self.client.update_product(1, "Tomate Rojo", 120, "kg", 2.7, 1)
        self.assertTrue(result)
    
    def test_delete_product(self):
        """Test deleting a product."""
        self.mock_rpc.call.return_value = True
        result = self.client.delete_from_id(1)
        self.assertTrue(result)


class TestUnitClient(unittest.TestCase):
    """Tests for UnitClient."""
    
    def setUp(self):
        self.mock_rpc = Mock()
        self.client = UnitClient(self.mock_rpc)
    
    def test_add_unit(self):
        """Test adding a unit."""
        self.mock_rpc.call.return_value = 1
        result = self.client.add("kg", active=1)
        self.assertEqual(result, 1)
    
    def test_get_all_units(self):
        """Test getting all units."""
        expected = [(1, "kg"), (2, "L")]
        self.mock_rpc.call.return_value = expected
        result = self.client.get_all()
        self.assertEqual(result, expected)
    
    def test_get_active_unit_names(self):
        """Test getting active unit names."""
        expected = ["kg", "L", "unidad"]
        self.mock_rpc.call.return_value = expected
        result = self.client.get_active_unit_names()
        self.assertEqual(result, expected)


class TestDishClient(unittest.TestCase):
    """Tests for DishClient."""
    
    def setUp(self):
        self.mock_rpc = Mock()
        self.client = DishClient(self.mock_rpc)
    
    def test_add_dish(self):
        """Test adding a dish."""
        self.mock_rpc.call.return_value = 1
        result = self.client.add_dish("Pizza Margherita", 12.99)
        self.assertEqual(result, 1)
    
    def test_get_all_dishes(self):
        """Test getting all dishes."""
        expected = [(1, "Pizza Margherita", 12.99)]
        self.mock_rpc.call.return_value = expected
        result = self.client.get_all_dishes()
        self.assertEqual(result, expected)
    
    def test_add_ingredient_to_dish(self):
        """Test adding ingredient to dish."""
        self.mock_rpc.call.return_value = True
        result = self.client.add_ingredient_to_dish(1, 5, 0.5)
        self.assertTrue(result)
    
    def test_get_ingredients_for_dish(self):
        """Test getting ingredients for dish."""
        expected = [(1, "Tomate", 0.5, "kg", 100)]
        self.mock_rpc.call.return_value = expected
        result = self.client.get_ingredients_for_dish(1)
        self.assertEqual(result, expected)
    
    def test_update_dish(self):
        """Test updating a dish."""
        self.mock_rpc.call.return_value = True
        result = self.client.update_dish("Pizza Especial", 15.99, 1)
        self.assertTrue(result)
    
    def test_delete_dish(self):
        """Test deleting a dish."""
        self.mock_rpc.call.return_value = True
        result = self.client.delete_from_id(1)
        self.assertTrue(result)
    
    def test_get_dish_by_name(self):
        """Test getting dish by name."""
        expected = (1, "Pizza Margherita", 12.99)
        self.mock_rpc.call.return_value = expected
        result = self.client.get_dish_by_name("Pizza Margherita")
        self.assertEqual(result, expected)


class TestSaleClient(unittest.TestCase):
    """Tests for SaleClient."""
    
    def setUp(self):
        self.mock_rpc = Mock()
        self.client = SaleClient(self.mock_rpc)
    
    def test_register_sale(self):
        """Test registering a sale."""
        self.mock_rpc.call.return_value = True
        result = self.client.register(1, "Pizza", 1, 12.99, [(1, 0.5)])
        self.assertTrue(result)
    
    def test_register_sale_product(self):
        """Test registering a product sale."""
        self.mock_rpc.call.return_value = True
        result = self.client.register(5, "Tomate", 10, 25.0, [(5, 1)], is_product=True)
        self.assertTrue(result)


class TestUserClient(unittest.TestCase):
    """Tests for UserClient."""
    
    def setUp(self):
        self.mock_rpc = Mock()
        self.client = UserClient(self.mock_rpc)
    
    def test_check_login_success(self):
        """Test successful login."""
        self.mock_rpc.call.side_effect = [True, "admin"]
        result = self.client.check_login("admin", "password")
        self.assertTrue(result)
        self.assertEqual(self.client.role, "admin")
    
    def test_check_login_failure(self):
        """Test failed login."""
        self.mock_rpc.call.return_value = False
        result = self.client.check_login("admin", "wrong")
        self.assertFalse(result)
    
    def test_create_user(self):
        """Test creating a user."""
        self.mock_rpc.call.return_value = 1
        result = self.client.create("newuser", "password", "employee")
        self.assertEqual(result, 1)


class TestClientWorkflows(unittest.TestCase):
    """Integration tests for client workflows."""
    
    def setUp(self):
        self.mock_rpc = Mock()
    
    def test_product_to_dish_workflow(self):
        """Test creating product and adding to dish."""
        mock_rpc = Mock()
        mock_rpc.call.side_effect = [1, 1, True]
        
        product_client = ProductClient(mock_rpc)
        dish_client = DishClient(mock_rpc)
        
        # Add product
        prod_id = product_client.add("Tomate", 100, "kg", 2.5)
        self.assertEqual(prod_id, 1)
        
        # Add dish
        dish_id = dish_client.add_dish("Pizza", 10.0)
        self.assertEqual(dish_id, 1)
        
        # Add ingredient
        ok = dish_client.add_ingredient_to_dish(dish_id, prod_id, 0.5)
        self.assertTrue(ok)


if __name__ == '__main__':
    unittest.main()
