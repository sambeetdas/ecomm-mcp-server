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






if __name__ == "__main__":
    mcp.run(transport='streamable-http')