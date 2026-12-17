import sqlite3
import numpy as np


# .py handling all of the data querying for answering questions about the final dataset.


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
print(f"Most:   {most[1]} (coil {most[0]}) with {most[2]}")
print(f"Fewest: {fewest[1]} (coil {fewest[0]}) with {fewest[2]}")


print("\n---\n") # SPACER


# WHICH COIL HAS THE MOST DEFECTS PER LENGTH (mm/1000=m)
cur.execute("""
    SELECT c.main_coil_id, 
        COUNT(*) / (c.coil_length / 1000.0) AS defects_per_meter, 
        COUNT(*) AS defect_count, 
        (c.coil_length / 1000.0) AS length
    FROM Defects d
    JOIN Coils c ON c.coil_id = d.coil_id
    GROUP BY c.coil_id, c.main_coil_id, c.coil_length
    ORDER BY defects_per_meter DESC
""")
for main_coil_id, per_meter, defect_count, length in cur.fetchall():
    print(f"{main_coil_id}: {per_meter} defects per meter. \tTotal Defects: {defect_count}\tLength: {length}")

print("\n---\n") # SPACER

# WHICH SIDE OF THE COIL HAS MORE DEFECTS?
cur.execute("""
    SELECT coil_side, COUNT(*) AS defects
    FROM Defects
    GROUP BY coil_side
    ORDER BY defects DESC
""")
rows = cur.fetchall()
total = sum(defects for side, defects in rows)
side_names = {0: "Interior", 1: "Exterior"}
for side, defects in rows:
    print(f"{side_names[side]}: {defects} ({(defects / total)*100}%)")


print("\n---\n") # SPACER

# (SELECT DISTINCT coil_id FROM Defects)
# This queries the unique coil ids that connect back to the coils table.
# We need these to only get the 10 coils that actually have information we can fundamentally care about.
# We have to then left join inspections to keep our coils if they match with the inspections coil id.
# COUNT (DISTINCT i.inspect_id) AS inspections
# Count number of unique inspections done on coil id.

cur.execute("""
    SELECT c.main_coil_id, COUNT(DISTINCT i.inspection_id) AS inspections
    FROM (SELECT DISTINCT coil_id FROM Defects) d
    JOIN Coils c ON c.coil_id = d.coil_id
    LEFT JOIN Inspections i ON i.main_coil_id = c.main_coil_id
    GROUP BY c.main_coil_id
    ORDER BY inspections DESC, c.main_coil_id
""")
rows = cur.fetchall()
inspected = [row for row in rows if row[1] > 0]
print(f"{len(inspected)} of {len(rows)} coils were inspected")
for main_coil_id, inspections in inspected:
    print(f"{main_coil_id}: {inspections}")


print("\n---\n") # SPACER


# GET DIFFERENCE IN WIDTH
cur.execute("""
    SELECT inspection_id, main_coil_id, initial_width - curr_width AS loss_width
    FROM Inspections
    WHERE curr_width < initial_width
    ORDER BY loss_width DESC
""")
rows = cur.fetchall()

#for inspection_id, main_coil_id, loss_width in rows:
#    print(inspection_id, main_coil_id, loss_width)

width_losses = np.array([loss_width for inspection_id, main_coil_id, loss_width in rows])

average = np.mean(width_losses)
std_dev = np.std(width_losses, ddof=1)
z_scores = (width_losses - average) / std_dev

print(f"Average loss: {average} mm")
print(f"Standard deviation: {std_dev} mm")

for i in range(len(rows)):
    inspection_id, main_coil_id, loss_width = rows[i]
    if z_scores[i] > 3 or z_scores[i] < -3: # OUTLIERS
        print(f"{inspection_id} {main_coil_id}: {loss_width} mm, z = {z_scores[i]}")
        

print("\n---\n") # SPACER


# NUMBER OF MAPPED DEFECTS PER INSPECTION 
cur.execute("""
    SELECT inspection_id, COUNT(*) AS num_defects
    FROM Mapped_Defects
    GROUP BY inspection_id
    ORDER BY num_defects DESC
""")
rows = cur.fetchall()
average = sum(num_defects for inspection_id, num_defects in rows) / len(rows)
print(f"Average: {average} across {len(rows)} inspections")
print(f"Highest: inspection {rows[0][0]} with {rows[0][1]}")