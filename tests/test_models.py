import pytest
import os
from modules.models.abs.database import Database
from models.product import Product
from models.dish import Dish
from models.sale import Sale
from models.user import User


def setup_inmemory_db():
    # Use sqlite in-memory DB for tests
    db = Database(":memory:")
    return db


def test_product_crud_and_stock():
    db = setup_inmemory_db()
    product_model = Product(db)

    # Add product
    prod_id = product_model.add("Tomate", 10, "kg", 1.5, sellable=1)
    assert prod_id is not None

    # Get by name
    p = product_model.get_by_name("Tomate")
    assert p is not None
    assert p[1] == "Tomate"

    # Update product
    ok = product_model.update_product(p[0], "Tomate R", 20, "kg", 2.0, sellable=1)
    assert ok
    p2 = product_model.get_by_id(p[0])
    assert p2[1] == "Tomate R"
    assert pytest.approx(p2[2]) == 20

    # Update stock
    product_model.update_stock(p[0], 15)
    p3 = product_model.get_by_id(p[0])
    assert pytest.approx(p3[2]) == 15

    # Delete
    assert product_model.delete_from_id(p[0])
    assert product_model.get_by_id(p[0]) is None


def test_dish_and_ingredients_and_sale():
    db = setup_inmemory_db()
    product_model = Product(db)
    dish_model = Dish(db)
    sale_model = Sale(db, product_model)

    # Add two products
    id_p1 = product_model.add("Harina", 100, "kg", 0.5, sellable=0)
    id_p2 = product_model.add("Queso", 50, "kg", 3.0, sellable=1)
    assert id_p1 and id_p2

    # Add dish
    dish_id = dish_model.add_dish("Margarita", 8.0)
    assert dish_id

    # Add ingredient (harina 0.5 kg per pizza)
    assert dish_model.add_ingredient_to_dish(dish_id, id_p1, 0.5)
    # Add ingredient queso
    assert dish_model.add_ingredient_to_dish(dish_id, id_p2, 0.2)

    ings = dish_model.get_ingredients_for_dish(dish_id)
    assert len(ings) >= 2

    # Register a sale of 2 pizzas (should consume stock)
    ingredients_used = [(id_p1, 0.5), (id_p2, 0.2)]
    ok = sale_model.register(dish_id, "Margarita", 2, 16.0, ingredients_used, is_product=False)
    assert ok

    # Check stock decreased
    p1 = product_model.get_by_id(id_p1)
    p2 = product_model.get_by_id(id_p2)
    assert pytest.approx(p1[2]) == 100 - 0.5 * 2
    assert pytest.approx(p2[2]) == 50 - 0.2 * 2


def test_user_creation_and_login():
    db = setup_inmemory_db()
    user_model = User(db)

    # Default users created in constructor
    assert user_model.check_login("admin", "admin")
    assert user_model.role == "admin"
    assert user_model.check_login("empleado", "1234")

    # Create a new user and check login
    user_model.create("testuser", "pw", "empleado")
    assert user_model.check_login("testuser", "pw")
