
import pyodbc
from flask import session
from services.util_service import UtilService

class UserService:
    def sign_up(self, first_name, last_name, email, password):
        """
        Registers a new user in the database.
        In a real app, the 'password' should be a securely hashed password.
        """
        # In production: password_hash = generate_password_hash(password)
        password_hash = password  # WARNING: For demonstration only. HASH PASSWORDS IN PRODUCTION.

        sql = "INSERT INTO Customers (FirstName, LastName, Email, PasswordHash) VALUES (?, ?, ?, ?)"
        conn = UtilService.get_db_connection()
        if not conn:
            return False, "Database connection failed."

        try:
            cursor = conn.cursor()
            cursor.execute(sql, first_name, last_name, email, password_hash)
            conn.commit()
            return True, "User registered successfully."
        except pyodbc.IntegrityError:
            # This error occurs if the email (UNIQUE constraint) already exists
            return False, "This email address is already registered."
        except pyodbc.Error as ex:
            print(f"Database error during sign up: {ex}")
            return False, "An error occurred during registration."
        finally:
            conn.close()


    def sign_in(self, email, password):
        """
        Authenticates a user and manages their session.
        """
        sql = "SELECT CustomerID, FirstName, PasswordHash FROM Customers WHERE Email = ?"
        conn = UtilService.get_db_connection()
        if not conn:
            return False, "Database connection failed."

        cursor = conn.cursor()
        cursor.execute(sql, email)
        user = cursor.fetchone()
        conn.close()

        if user:
            # In production: check_password_hash(user.PasswordHash, password)
            # This comparison is insecure and for demonstration only.
            if user.PasswordHash == password:
                # Store user info in session
                session['user_id'] = user.CustomerID
                session['user_name'] = user.FirstName
                return True, "Login successful."
            else:
                return False, "Invalid password."
        else:
            return False, "Email not found."