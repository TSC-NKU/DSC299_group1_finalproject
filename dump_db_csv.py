import csv, sqlite3

conn = sqlite3.connect('final.db')
cursor = conn.cursor()

# Get all table names in the database
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = [row[0] for row in cursor.fetchall()]

for table_name in tables:
  cursor.execute(f'SELECT * FROM "{table_name}"')
  rows = cursor.fetchall()
  headers = [description[0] for description in cursor.description]

  with open(f'dump/{table_name}.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(headers)
    writer.writerows(rows)

conn.close()