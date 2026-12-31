from main import get_db_connection

conn = get_db_connection()

cursor = conn.cursor()
cursor.execute("SELECT current_database();")

result = cursor.fetchone()

print("Successfully connected to PostgreSQL!")
print("Database:", result[0])

cursor.close()
conn.close()