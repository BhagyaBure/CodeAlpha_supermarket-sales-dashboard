from database import create_users_table, DB_PATH

create_users_table()

print("Database created successfully!")
print("Database location:", DB_PATH)