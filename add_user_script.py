from services.product_service import ProductService

if __name__ == "__main__":
    service = ProductService()
    username = "Sambeet Das"
    email = "sambeet@gmail.com"
    password = "Password123"
    user_id = service.add_user(username, email, password)
    if user_id:
        print(f"User added successfully with ID: {user_id}")
    else:
        print("Failed to add user.")
