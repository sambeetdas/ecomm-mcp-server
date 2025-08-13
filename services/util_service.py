import pyodbc

class UtilService:
    @staticmethod
    def get_db_connection():
        """
        Placeholder for your database connection function.
        Connects to the MS SQL Server database and returns a connection object.
        """
        try:
            # Replace with your actual connection string
            conn_str = (
                r'DRIVER={ODBC Driver 17 for SQL Server};'
                r'SERVER=DESKTOP-JROCJVQ;'
                r'DATABASE=mcp-ecomm;'
                r'UID=sa;'
                r'PWD=Sambeet@123;'
            )
            conn = pyodbc.connect(conn_str)
            return conn
        except pyodbc.Error as ex:
            sqlstate = ex.args[0]
            print(f"Database connection error: {sqlstate}")
            return None
    