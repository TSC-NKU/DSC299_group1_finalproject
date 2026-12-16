import sqlite3

# Querying from final.db
con = sqlite3.connect("final.db")
cur = con.cursor()

# FINDING THE COIL WITH THE MOST AND LEAST DEFECTS
cur.execute("""
    SELECT c.coil_id, c.main_coil_id, COUNT(*) AS defects
    FROM Defects d
    JOIN Coils c ON c.coil_id = d.coil_id
    GROUP BY c.coil_id, c.main_coil_id
    ORDER BY defects DESC
""")
rows = cur.fetchall()
most, fewest = rows[0], rows[-1]
print(f"Most:   {most[1]} (coil {most[0]}) with {most[2]:,}")
print(f"Fewest: {fewest[1]} (coil {fewest[0]}) with {fewest[2]:,}")