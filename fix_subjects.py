import sqlite3

conn = sqlite3.connect("feedback.db")
cursor = conn.cursor()

cursor.execute("""
UPDATE feedback
SET subject = 'Java'
WHERE subject = '' OR subject IS NULL
""")

conn.commit()
conn.close()

print("Old feedback fixed")
