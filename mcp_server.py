from typing import Any
import httpx
from mcp.server.fastmcp import FastMCP
from services.user_service import UserService
from services.product_service import ProductService
from services.order_service import OrderService

mcp = FastMCP("ecomm")

user_service = UserService()
product_service = ProductService()
order_service = OrderService()

@mcp.tool()
async def sign_in(email, password):
    """
    Authenticates a user and manages their session.

    Args:
    email: email address of the user to signin
    password: password of the user to signin
    """
    return user_service.sign_in(email, password) 

@mcp.tool()  
async def sign_up(first_name, last_name, email, password):
    """
    Registers a new user in the database.
    In a real app, the 'password' should be a securely hashed password.

    Args:
    first_name: first name of the user
    last_name: last name of the user
    email: email address of the user to signin
    password: password of the user to signin
    """
    return user_service.sign_up(first_name, last_name, email, password)

@mcp.tool()
async def get_all_products():
    """
    Retrieves all products from the database.
    """
    return product_service.get_all_products()

@mcp.tool()
async def get_product_by_id(product_id):
    """
    Retrieves a single product by its ID.

    Args:
    product_id: ID of the product to retrieve it details.
    """
    return product_service.get_product_by_id(product_id)

@mcp.tool()
async def add_to_cart(self, customer_id, product_id, quantity):
        """
        Adds a specified quantity of a product to the user's session cart.

        Args:
        customer_id: ID of the user/customer adding to cart
        product_id: ID of the product being ordered
        quantity: number of units being ordered
        """
        return order_service.add_to_cart(customer_id, product_id, quantity)

@mcp.tool()
async def place_order(customer_id, product_id, quantity):
    """
    Places an order for a product.

    Args:
    customer_id: ID of the customer or user placing the order
    product_id: ID of the product being ordered
    quantity: number of units being ordered
    """
    return order_service.place_order(customer_id, product_id, quantity)

@mcp.tool()
async def cancel_order(self, order_id, customer_id):
    """
    Cancels an entire order and restores product stock levels.
    Ensures the user canceling the order is the one who placed it.

    Args:
    order_id: ID of the order to cancel
    customer_id: ID of the customer who placed the order    
    """
    return order_service.cancel_order(order_id, customer_id)

if __name__ == "__main__":
    mcp.run(transport='streamable-http')