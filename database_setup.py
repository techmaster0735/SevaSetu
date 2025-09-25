import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_database():
    """Create the SevaSetu database if it doesn't exist"""
    try:
        # Database connection parameters
        host = os.getenv('DB_HOST', 'localhost')
        user = os.getenv('DB_USER', 'root')
        password = os.getenv('DB_PASSWORD', 'password')
        database_name = 'sevasetu_db'
        
        # Connect to MySQL server (without specifying database)
        connection = mysql.connector.connect(
            host=host,
            user=user,
            password=password
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Create database if it doesn't exist
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {database_name}")
            print(f"Database '{database_name}' created successfully or already exists")
            
            # Create a user for the application (optional)
            try:
                cursor.execute(f"CREATE USER IF NOT EXISTS 'sevasetu_user'@'localhost' IDENTIFIED BY 'sevasetu_pass'")
                cursor.execute(f"GRANT ALL PRIVILEGES ON {database_name}.* TO 'sevasetu_user'@'localhost'")
                cursor.execute("FLUSH PRIVILEGES")
                print("Database user created and privileges granted")
            except Error as e:
                print(f"User creation warning: {e}")
            
            cursor.close()
            connection.close()
            
            return True
            
    except Error as e:
        print(f"Error creating database: {e}")
        return False

def test_connection():
    """Test database connection"""
    try:
        host = os.getenv('DB_HOST', 'localhost')
        user = os.getenv('DB_USER', 'root')
        password = os.getenv('DB_PASSWORD', 'password')
        database = 'sevasetu_db'
        
        connection = mysql.connector.connect(
            host=host,
            database=database,
            user=user,
            password=password
        )
        
        if connection.is_connected():
            db_info = connection.get_server_info()
            print(f"Successfully connected to MySQL Server version {db_info}")
            
            cursor = connection.cursor()
            cursor.execute("SELECT DATABASE();")
            record = cursor.fetchone()
            print(f"Connected to database: {record}")
            
            cursor.close()
            connection.close()
            return True
            
    except Error as e:
        print(f"Error connecting to database: {e}")
        return False

if __name__ == "__main__":
    print("Setting up SevaSetu Database...")
    
    if create_database():
        print("Database setup completed successfully!")
        
        if test_connection():
            print("Database connection test passed!")
        else:
            print("Database connection test failed!")
    else:
        print("Database setup failed!")