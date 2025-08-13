import pyodbc
from flask import session
from services.util_service import UtilService

class ProductService:    
    def get_all_products(self):
        """
        Retrieves all products from the database.
        """
        sql = "SELECT ProductID, Name, Description, Price, Stock FROM Products WHERE Stock > 0"
        conn = UtilService.get_db_connection()
        if not conn:
            return None

        cursor = conn.cursor()
        cursor.execute(sql)
        # Fetch all rows and convert to a list of dictionaries for easier use
        products = [dict(zip([column[0] for column in cursor.description], row)) for row in cursor.fetchall()]
        conn.close()
        return products


    def get_product_by_id(self, product_id):
        """
        Retrieves a single product by its ID.
        """
        sql = "SELECT ProductID, Name, Description, Price, Stock FROM Products WHERE ProductID = ?"
        conn = UtilService.get_db_connection()
        if not conn:
            return None

        cursor = conn.cursor()
        cursor.execute(sql, product_id)
        row = cursor.fetchone()
        conn.close()

        if row:
            # Convert the row to a dictionary
            product = dict(zip([column[0] for column in cursor.description], row))
            return product
        return None

        def add_user(self, username, email, password):
            """
            Adds a new user to the Users table.
            """
            sql = """
                INSERT INTO Users (Username, Email, Password)
                VALUES (?, ?, ?)
            """
            conn = UtilService.get_db_connection()
            if not conn:
                return None

            cursor = conn.cursor()
            try:
                cursor.execute(sql, (username, email, password))
                conn.commit()
                user_id = cursor.lastrowid if hasattr(cursor, 'lastrowid') else None
            except Exception as e:
                conn.rollback()
                conn.close()
                return None
            conn.close()
            return user_id