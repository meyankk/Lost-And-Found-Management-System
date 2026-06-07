# db_config.py
import mysql.connector
from mysql.connector import Error

def get_connection():
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',        # change if needed
            password='incorrect',  # change this to your MySQL root password
            database='reclaim_half_db',
            auth_plugin='mysql_native_password'  # sometimes helps on certain setups
        )
        if connection.is_connected():
            return connection
        else:
            print("DB: connection attempted but not connected.")
            return None
    except Error as e:
        print(f"DB connection error: {e}")
        return None
