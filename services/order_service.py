import pyodbc
from services.util_service import UtilService
from services.product_service import ProductService   

class OrderService:
    def add_to_cart(self, customer_id, product_id, quantity):
        """
        Adds a specified quantity of a product to the user's cart.
        """
        
        product_service = ProductService()
        product = product_service.get_product_by_id(product_id)

        if not product:
            return False, "Product not found."

        if product['Stock'] < quantity:
            return False, "Not enough stock available."

        conn = UtilService.get_db_connection()
        if not conn:
            return False, "Database connection failed."
        cursor = conn.cursor()

        try:

            # Start a transaction
            conn.autocommit = False

            # 1. Calculate total amount
            total_amount = sum(product['Stock'] * quantity)

            sql_insert_cart = "INSERT INTO Carts (CustomerID, ProductID, TotalAmount) OUTPUT INSERTED.CartID VALUES (?, ?, ?)"
            cursor.execute(sql_insert_cart, customer_id, product_id, total_amount)
            cart_id = cursor.fetchone()[0]

            conn.commit()
            return True, f"Added to Cart {cart_id} successfully."
    
        except pyodbc.Error as ex:
            # If any error occurs, rollback all changes
            if conn:
                conn.rollback()
            print(f"Database error during order placement: {ex}")
            return False, "An error occurred while placing your order."
        finally:
            if conn:
                conn.close()

    def get_cart(self, customer_id, product_id):
        """
        Retrieves the user's cart items.
        """
        sql = "SELECT CartID, TotalAmount FROM Carts WHERE CustomerID = ? and ProductID = ?"
        conn = UtilService.get_db_connection()
        if not conn:
            return None

        cursor = conn.cursor()
        cursor.execute(sql, customer_id, product_id)
        cart_items = cursor.fetchall()
        conn.close()

        # Convert to a list of dictionaries for easier use
        return [dict(zip([column[0] for column in cursor.description], row)) for row in cart_items]

    def delete_from_cart(self, customer_id, product_id):
        """
        Deletes a specific product from the user's cart.
        """
        sql = "DELETE FROM Carts WHERE CustomerID = ? AND ProductID = ?"
        conn = UtilService.get_db_connection()
        if not conn:
            return False, "Database connection failed."

        cursor = conn.cursor()
        try:
            cursor.execute(sql, customer_id, product_id)
            conn.commit()
            return True, "Product removed from cart successfully."
        except pyodbc.Error as ex:
            conn.rollback()
            print(f"Database error during cart deletion: {ex}")
            return False, "An error occurred while removing the product from your cart."
        finally:
            conn.close()

    def place_order(self, customer_id, product_id, quantity):
        """
        Creates an order from the items in the user's cart.
        This function should be executed within a database transaction.
        """
        cart = self.get_cart(customer_id, product_id)
        if not cart:
            return False, "Your cart is empty."

        conn = UtilService.get_db_connection()
        if not conn:
            return False, "Database connection failed."

        cursor = conn.cursor()
        try:
            # Start a transaction
            conn.autocommit = False

            # 2. Create the main order record
            sql_insert_order = "INSERT INTO Orders (CustomerID, TotalAmount) OUTPUT INSERTED.OrderID VALUES (?, ?)"
            cursor.execute(sql_insert_order, customer_id, cart[0]['TotalAmount'])
            order_id = cursor.fetchone()[0]

            # 3. Add items to OrderDetails and update stock
            sql_insert_details = "INSERT INTO OrderDetails (OrderID, ProductID, Quantity, Price) VALUES (?, ?, ?, ?)"
            sql_update_stock = "UPDATE Products SET Stock = Stock - ? WHERE ProductID = ?"

            for product_id_str, item in cart:
                product_id = int(product_id_str)
                quantity = item['quantity']
                price = item['price']

                # Check stock one more time before committing
                stock_check_cursor = conn.cursor()
                stock_check_cursor.execute("SELECT Stock FROM Products WHERE ProductID = ?", product_id)
                current_stock = stock_check_cursor.fetchone()[0]
                if current_stock < quantity:
                    conn.rollback() # Rollback transaction
                    return False, f"Not enough stock for product ID {product_id}."

                # Insert into order details
                cursor.execute(sql_insert_details, order_id, product_id, quantity, price)
                # Update product stock
                cursor.execute(sql_update_stock, quantity, product_id)

            # Commit the transaction
            conn.commit()

            # 4. Clear the cart from the session
            self.delete_from_cart(customer_id, product_id)

            return True, f"Order {order_id} placed successfully."

        except pyodbc.Error as ex:
            # If any error occurs, rollback all changes
            if conn:
                conn.rollback()
            print(f"Database error during order placement: {ex}")
            return False, "An error occurred while placing your order."
        finally:
            if conn:
                conn.close()

    def cancel_order(self, order_id, customer_id):
        """
        Cancels an entire order and restores product stock levels.
        Ensures the user canceling the order is the one who placed it.
        """
        conn = UtilService.get_db_connection()
        if not conn:
            return False, "Database connection failed."

        cursor = conn.cursor()
        try:
            # Start a transaction
            conn.autocommit = False

            # 1. Verify the order belongs to the customer
            cursor.execute("SELECT CustomerID FROM Orders WHERE OrderID = ?", order_id)
            order = cursor.fetchone()
            if not order or order.CustomerID != customer_id:
                conn.rollback()
                return False, "Order not found or you do not have permission to cancel it."

            # 2. Get all items from the order to restore stock
            cursor.execute("SELECT ProductID, Quantity FROM OrderDetails WHERE OrderID = ?", order_id)
            order_items = cursor.fetchall()

            # 3. Restore stock for each product
            sql_restore_stock = "UPDATE Products SET Stock = Stock + ? WHERE ProductID = ?"
            for item in order_items:
                cursor.execute(sql_restore_stock, item.Quantity, item.ProductID)

            # 4. Delete the order details and then the order itself.
            #    Alternatively, you could add an 'OrderStatus' column and set it to 'Cancelled'.
            cursor.execute("DELETE FROM OrderDetails WHERE OrderID = ?", order_id)
            cursor.execute("DELETE FROM Orders WHERE OrderID = ?", order_id)

            # Commit the transaction
            conn.commit()
            return True, "Order has been successfully cancelled."

        except pyodbc.Error as ex:
            if conn:
                conn.rollback()
            print(f"Database error during order cancellation: {ex}")
            return False, "An error occurred while cancelling your order."
        finally:
            if conn:
                conn.close()