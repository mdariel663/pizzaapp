"""Tests for ProductClient functionality."""

import unittest
from unittest.mock import Mock
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from client.services.product_client import ProductClient


class TestProductClientOperations(unittest.TestCase):
    """Comprehensive tests for ProductClient operations."""
    
    def setUp(self):
        self.mock_rpc = Mock()
        self.client = ProductClient(self.mock_rpc)
    
    def test_product_creation(self):
        """Test creating a product."""
        self.mock_rpc.call.return_value = 1
        result = self.client.add("Tomato", 50, "kg", 1.5, 1)
        self.assertEqual(result, 1)
    
    def test_product_retrieval_all(self):
        """Test retrieving all products."""
        expected = [(1, "Tomato", 50, "kg", 1.5, 1)]
        self.mock_rpc.call.return_value = expected
        result = self.client.get_all()
        self.assertEqual(len(result), 1)
    
    def test_product_retrieval_by_id(self):
        """Test retrieving product by ID."""
        expected = (1, "Tomato", 50, "kg", 1.5, 1)
        self.mock_rpc.call.return_value = expected
        result = self.client.get_by_id(1)
        self.assertEqual(result[0], 1)
    
    def test_product_update(self):
        """Test updating a product."""
        self.mock_rpc.call.return_value = True
        result = self.client.update_product(1, "Fresh", 60, "kg", 1.7, 1)
        self.assertTrue(result)
    
    def test_product_deletion(self):
        """Test deleting a product."""
        self.mock_rpc.call.return_value = True
        result = self.client.delete_from_id(1)
        self.assertTrue(result)
    
    def test_product_stock_update(self):
        """Test updating product stock."""
        self.mock_rpc.call.return_value = True
        result = self.client.update_stock(1, 75)
        self.assertTrue(result)
    
    def test_empty_product_list(self):
        """Test handling empty product list."""
        self.mock_rpc.call.return_value = []
        result = self.client.get_all()
        self.assertEqual(len(result), 0)
    
    def test_product_not_found(self):
        """Test handling product not found."""
        self.mock_rpc.call.return_value = None
        result = self.client.get_by_name("NonExistent")
        self.assertIsNone(result)


if __name__ == '__main__':
    unittest.main()
