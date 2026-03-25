import sqlite3

conn = sqlite3.connect("feedback.db")
cursor = conn.cursor()

cursor.execute("SELECT DISTINCT subject FROM feedback;")
subjects = cursor.fetchall()

conn.close()

print("Subjects in DB:")
for s in subjects:
    print(s[0])
