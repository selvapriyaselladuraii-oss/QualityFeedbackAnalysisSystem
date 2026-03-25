import sqlite3

conn = sqlite3.connect("feedback.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM feedback")
rows = cursor.fetchall()

conn.close()

print("Total rows:", len(rows))
for r in rows:
    print(r)
