import sqlite3

def test_connection():
    try:
        # 1. Open the connection to your database file
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        
        print("Successfully connected to database.db!")
        
        # 2. Let's look at what tables you created manually
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        print("\nYour Database Tables:")
        for table in tables:
            print(f"- {table[0]}")
            
        # 3. Always close the connection when done
        conn.close()
        
    except sqlite3.Error as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    test_connection()