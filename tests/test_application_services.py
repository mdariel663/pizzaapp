"""
Tests for Application-layer services (server-side).
These tests validate business logic for products, units, dishes, sales, and users.
"""

import unittest
from unittest.mock import Mock, MagicMock, patch
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from application.services.product_service import ProductService
from application.services.unit_service import UnitService
from application.services.dish_service import DishService
from application.services.sale_service import SaleService
from application.services.user_service import UserService


class TestProductService(unittest.TestCase):
    """Tests for ProductService business logic."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_repo = Mock()
        self.service = ProductService(self.mock_repo)
    
    def test_add_product(self):
        """Test adding a product."""
        self.mock_repo.add.return_value = 1
        
        result = self.service.add("Tomate", 100, "kg", 2.5, sellable=1)
        
        self.mock_repo.add.assert_called_once_with("Tomate", 100, "kg", 2.5, 1)
        self.assertEqual(result, 1)
    
    def test_get_all_products(self):
        """Test retrieving all products."""
        expected_products = [
            (1, "Tomate", 100, "kg", 2.5, 1),
            (2, "Cebolla", 50, "kg", 1.5, 0)
        ]
        self.mock_repo.get_all.return_value = expected_products
        
        result = self.service.get_all()
        
        self.mock_repo.get_all.assert_called_once()
        self.assertEqual(result, expected_products)
    
    def test_get_product_by_name(self):
        """Test getting product by name."""
        expected_product = (1, "Tomate", 100, "kg", 2.5, 1)
        self.mock_repo.get_by_name.return_value = expected_product
        
        result = self.service.get_by_name("Tomate")
        
        self.mock_repo.get_by_name.assert_called_once_with("Tomate")
        self.assertEqual(result, expected_product)
    
    def test_get_product_by_id(self):
        """Test getting product by ID."""
        expected_product = (1, "Tomate", 100, "kg", 2.5, 1)
        self.mock_repo.get_by_id.return_value = expected_product
        
        result = self.service.get_by_id(1)
        
        self.mock_repo.get_by_id.assert_called_once_with(1)
        self.assertEqual(result, expected_product)
    
    def test_update_product(self):
        """Test updating a product."""
        self.mock_repo.update.return_value = True
        
        result = self.service.update(1, "Tomate Rojo", 120, "kg", 2.7, 1)
        
        self.mock_repo.update.assert_called_once_with(1, "Tomate Rojo", 120, "kg", 2.7, 1)
        self.assertTrue(result)
    
    def test_delete_product(self):
        """Test deleting a product."""
        self.mock_repo.delete.return_value = True
        
        result = self.service.delete(1)
        
        self.mock_repo.delete.assert_called_once_with(1)
        self.assertTrue(result)
    
    def test_update_stock(self):
        """Test updating product stock."""
        self.mock_repo.update_stock.return_value = True
        
        self.service.update_stock(1, 150)
        
        self.mock_repo.update_stock.assert_called_once_with(1, 150)


class TestUnitService(unittest.TestCase):
    """Tests for UnitService business logic."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_repo = Mock()
        self.service = UnitService(self.mock_repo)
    
    def test_add_unit(self):
        """Test adding a unit."""
        self.mock_repo.add.return_value = 1
        
        result = self.service.add("kg")
        
        self.mock_repo.add.assert_called_once_with("kg")
        self.assertEqual(result, 1)
    
    def test_get_all_units(self):
        """Test getting all units."""
        expected_units = [(1, "kg"), (2, "L"), (3, "unidad")]
        self.mock_repo.get_all.return_value = expected_units
        
        result = self.service.get_all()
        
        self.mock_repo.get_all.assert_called_once()
        self.assertEqual(result, expected_units)
    
    def test_delete_unit(self):
        """Test deleting a unit."""
        self.mock_repo.delete.return_value = True
        
        result = self.service.delete(1)
        
        self.mock_repo.delete.assert_called_once_with(1)
        self.assertTrue(result)


class TestDishService(unittest.TestCase):
    """Tests for DishService business logic."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_repo = Mock()
        self.service = DishService(self.mock_repo)
    
    def test_add_dish(self):
        """Test adding a dish."""
        self.mock_repo.add.return_value = 1
        
        result = self.service.add("Pizza Margherita", 12.99)
        
        self.mock_repo.add.assert_called_once_with("Pizza Margherita", 12.99)
        self.assertEqual(result, 1)
    
    def test_get_all_dishes(self):
        """Test getting all dishes."""
        expected_dishes = [
            (1, "Pizza Margherita", 12.99),
            (2, "Pizza Pepperoni", 14.99)
        ]
        self.mock_repo.get_all.return_value = expected_dishes
        
        result = self.service.get_all()
        
        self.mock_repo.get_all.assert_called_once()
        self.assertEqual(result, expected_dishes)
    
    def test_get_dish_by_name(self):
        """Test getting dish by name."""
        expected_dish = (1, "Pizza Margherita", 12.99)
        self.mock_repo.get_by_name.return_value = expected_dish
        
        result = self.service.get_by_name("Pizza Margherita")
        
        self.mock_repo.get_by_name.assert_called_once_with("Pizza Margherita")
        self.assertEqual(result, expected_dish)
    
    def test_update_dish(self):
        """Test updating a dish."""
        self.mock_repo.update.return_value = True
        
        result = self.service.update(1, "Pizza Especial", 15.99)
        
        self.mock_repo.update.assert_called_once_with(1, "Pizza Especial", 15.99)
        self.assertTrue(result)
    
    def test_delete_dish(self):
        """Test deleting a dish."""
        self.mock_repo.delete.return_value = True
        
        result = self.service.delete(1)
        
        self.mock_repo.delete.assert_called_once_with(1)
        self.assertTrue(result)
    
    def test_add_ingredient_to_dish(self):
        """Test adding ingredient to dish."""
        self.mock_repo.add_ingredient_to_dish.return_value = True
        
        result = self.service.add_ingredient_to_dish(1, 5, 0.5)
        
        self.mock_repo.add_ingredient_to_dish.assert_called_once_with(1, 5, 0.5)
        self.assertTrue(result)
    
    def test_get_ingredients_for_dish(self):
        """Test getting ingredients for dish."""
        expected_ingredients = [
            (1, "Tomate", 0.5, "kg", 100),
            (2, "Mozzarella", 0.2, "kg", 50)
        ]
        self.mock_repo.get_ingredients_for_dish.return_value = expected_ingredients
        
        result = self.service.get_ingredients_for_dish(1)
        
        self.mock_repo.get_ingredients_for_dish.assert_called_once_with(1)
        self.assertEqual(result, expected_ingredients)


class TestSaleService(unittest.TestCase):
    """Tests for SaleService business logic."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_repo = Mock()
        self.service = SaleService(self.mock_repo)
    
    def test_register_sale(self):
        """Test registering a sale."""
        self.mock_repo.add.return_value = 1
        
        result = self.service.register(
            item_id=1,
            item_name="Pizza",
            quantity=2,
            total_amount=25.98,
            ingredients_used=[(1, 1), (2, 0.5)],
            is_product=False
        )
        
        self.mock_repo.add.assert_called_once()
        self.assertEqual(result, 1)
    
    def test_get_all_sales(self):
        """Test getting all sales."""
        expected_sales = [
            (1, 1, "Pizza", 2, 25.98, "2024-01-01"),
            (2, 5, "Tomate", 10, 25.0, "2024-01-01")
        ]
        self.mock_repo.get_all.return_value = expected_sales
        
        result = self.service.get_all()
        
        self.mock_repo.get_all.assert_called_once()
        self.assertEqual(result, expected_sales)
    
    def test_get_summary(self):
        """Test getting sales summary."""
        # Mock the repository to return sales data
        sales_data = [
            (1, 1, "Pizza", 2, 25.98, "2024-01-01"),
            (2, 1, "Pizza", 1, 12.99, "2024-01-01")
        ]
        self.mock_repo.get_all.return_value = sales_data
        self.mock_repo.get_total_cost.return_value = 15.0
        
        result = self.service.get_summary()
        
        self.assertIsNotNone(result)
        self.assertIn('total_sales', result)
        self.assertIn('total_cost', result)
        self.assertIn('profit', result)


class TestUserService(unittest.TestCase):
    """Tests for UserService business logic."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_repo = Mock()
        self.service = UserService(self.mock_repo)
    
    def test_check_login_success(self):
        """Test successful login."""
        self.mock_repo.get_by_username.return_value = (1, "admin", "hashed_password", "admin")
        
        with patch('application.services.user_service.check_password', return_value=True):
            result = self.service.check_login("admin", "password123")
            self.assertTrue(result)
    
    def test_check_login_failure_wrong_password(self):
        """Test login failure with wrong password."""
        self.mock_repo.get_by_username.return_value = (1, "admin", "hashed_password", "admin")
        
        with patch('application.services.user_service.check_password', return_value=False):
            result = self.service.check_login("admin", "wrongpassword")
            self.assertFalse(result)
    
    def test_check_login_failure_user_not_found(self):
        """Test login failure when user not found."""
        self.mock_repo.get_by_username.return_value = None
        
        result = self.service.check_login("nonexistent", "password")
        self.assertFalse(result)
    
    def test_add_user(self):
        """Test adding a user."""
        self.mock_repo.add.return_value = 1
        
        with patch('application.services.user_service.hash_password', return_value="hashed"):
            result = self.service.add("newuser", "password", "employee")
            self.assertEqual(result, 1)
    
    def test_get_all_users(self):
        """Test getting all users."""
        expected_users = [
            (1, "admin", "hashed", "admin"),
            (2, "employee", "hashed", "employee")
        ]
        self.mock_repo.get_all.return_value = expected_users
        
        result = self.service.get_all()
        
        self.mock_repo.get_all.assert_called_once()
        self.assertEqual(result, expected_users)
    
    def test_get_role(self):
        """Test getting current user role."""
        self.service.current_user_id = 1
        self.mock_repo.get_by_id.return_value = (1, "admin", "hashed", "admin")
        
        result = self.service.get_role()
        
        self.mock_repo.get_by_id.assert_called_once_with(1)
        self.assertEqual(result, "admin")


class TestServiceIntegration(unittest.TestCase):
    """Integration tests for services working together."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_product_repo = Mock()
        self.mock_unit_repo = Mock()
        self.mock_dish_repo = Mock()
        self.mock_sale_repo = Mock()
        self.mock_user_repo = Mock()
        
        self.product_service = ProductService(self.mock_product_repo)
        self.unit_service = UnitService(self.mock_unit_repo)
        self.dish_service = DishService(self.mock_dish_repo)
        self.sale_service = SaleService(self.mock_sale_repo)
        self.user_service = UserService(self.mock_user_repo)
    
    def test_complete_workflow_login_create_sell(self):
        """Test complete workflow: login, create product/dish, register sale."""
        # Step 1: User login
        self.mock_user_repo.get_by_username.return_value = (1, "admin", "hashed", "admin")
        with patch('application.services.user_service.check_password', return_value=True):
            login_result = self.user_service.check_login("admin", "password")
            self.assertTrue(login_result)
        
        # Step 2: Add product
        self.mock_product_repo.add.return_value = 1
        product_id = self.product_service.add("Tomate", 100, "kg", 2.5)
        self.assertEqual(product_id, 1)
        
        # Step 3: Add dish
        self.mock_dish_repo.add.return_value = 2
        dish_id = self.dish_service.add("Pizza", 12.99)
        self.assertEqual(dish_id, 2)
        
        # Step 4: Add ingredient to dish
        self.mock_dish_repo.add_ingredient_to_dish.return_value = True
        ingredient_result = self.dish_service.add_ingredient_to_dish(dish_id, product_id, 0.5)
        self.assertTrue(ingredient_result)
        
        # Step 5: Register sale
        self.mock_sale_repo.add.return_value = 1
        sale_id = self.sale_service.register(
            dish_id,
            "Pizza",
            1,
            12.99,
            [(product_id, 0.5)],
            is_product=False
        )
        self.assertEqual(sale_id, 1)
    
    def test_product_and_unit_integration(self):
        """Test integration between product and unit services."""
        # Add unit
        self.mock_unit_repo.add.return_value = 1
        unit_id = self.unit_service.add("kg")
        self.assertEqual(unit_id, 1)
        
        # Add product with that unit
        self.mock_product_repo.add.return_value = 1
        product_id = self.product_service.add("Tomate", 100, "kg", 2.5)
        self.assertEqual(product_id, 1)


if __name__ == '__main__':
    unittest.main()
