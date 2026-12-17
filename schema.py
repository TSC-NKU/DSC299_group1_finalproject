
import sqlite3
import pandas as pd

coils_file = "csv/AP4_PTec_Coils.csv"
defect_file = "csv/AP4_Ptec_Defect_Maps_10-coils.csv"
comments_file = "csv/FLInspectionComments.csv"
mapped_file = "csv/tblFlatInspectionMappedDefects.csv"
inspection_file = "csv/tblFLInspection.csv"

df_coil = pd.read_csv(coils_file)
df_defect = pd.read_csv(defect_file)
df_comments = pd.read_csv(comments_file)
df_mapped = pd.read_csv(mapped_file)
df_inspection = pd.read_csv(inspection_file)

clean_coil = df_coil.drop_duplicates()
clean_defect = df_defect.drop_duplicates()
clean_mapped = df_mapped.drop_duplicates()
clean_inspection = df_inspection.drop_duplicates()
clean_comments = df_comments.drop_duplicates()

clean_coil['StartTime'] = pd.to_datetime(clean_coil['StartTime'], format='%m/%d/%Y %H:%M:%S:%f')
clean_coil['EndTime'] = pd.to_datetime(clean_coil['EndTime'], format='%m/%d/%Y %H:%M:%S:%f')
clean_coil['TotalTime'] = (clean_coil['EndTime'] - clean_coil['StartTime']).dt.total_seconds()
clean_coil['BdeCoilId'] = clean_coil['BdeCoilId'].str.upper()

clean_mapped = clean_mapped[clean_mapped['Length'] > 0]

clean_inspection = clean_inspection[clean_inspection['InitialWidth'] > 0]
clean_inspection = clean_inspection[clean_inspection['TotalLength'] > 0]
clean_inspection = clean_inspection[clean_inspection['isActive'] == 1]

sql_coil = clean_coil[['CoilId', 'TotalTime', 'Length', 'Width', 'Thickness', 'Weight', 'BdeCoilId', 'LastDefectId']]
sql_coil = sql_coil.rename(columns={'CoilId': 'coil_id', 'TotalTime': 'total_time', 'Length': 'coil_length', 'Width': 'coil_width', 'Thickness': 'coil_thickness', 'Weight': 'coil_weight', 'BdeCoilId': 'main_coil_id', 'LastDefectId': 'last_defect_id'})

sql_defect = clean_defect[['CoilId', 'DefectId', 'Side', 'PositionMD', 'PositionCD']]
sql_defect = sql_defect.rename(columns={'CoilId': 'coil_id', 'DefectId': 'defect_id', 'Side': 'coil_side', 'PositionMD': 'defect_length', 'PositionCD': 'defect_width'})

sql_mapped = clean_mapped[['InspectionMappedDefectID', 'InspectionProcessID', 'DefectCodeID', 'SideID', 'Length', 'Description']]
sql_mapped = sql_mapped.rename(columns={'InspectionMappedDefectID': 'mapped_id', 'InspectionProcessID': 'inspection_id', 'DefectCodeID': 'defect_code', 'SideID': 'side_id', 'Length': 'defect_length', 'Description': 'description'})

sql_inspection = clean_inspection[['FLInspectionID', 'ExitCoilNumber', 'CurrentGuage', 'CurrentWidth', 'InitialWidth', 'NetWeight', 'TotalLength']]
sql_inspection = sql_inspection.rename(columns={'FLInspectionID': 'inspection_id', 'ExitCoilNumber': 'main_coil_id', 'CurrentGuage': 'coil_thickness', 'CurrentWidth': 'curr_width', 'InitialWidth': 'initial_width', 'NetWeight': 'net_weight', 'TotalLength': 'total_length'})

con = sqlite3.connect("final.db")
cur = con.cursor()
cur.executescript("""
    DROP TABLE IF EXISTS Inspections;
    DROP TABLE IF EXISTS Mapped_Defects;
    DROP TABLE IF EXISTS Defects;
    DROP TABLE IF EXISTS Coils;
    CREATE TABLE IF NOT EXISTS Coils (
        coil_id INTEGER NOT NULL PRIMARY KEY,
        total_time INTEGER NOT NULL,
        coil_length INTEGER NOT NULL,
        coil_width FLOAT NOT NULL,
        coil_thickness FLOAT NOT NULL,
        coil_weight FLOAT NOT NULL,
        main_coil_id VARCHAR(15) NOT NULL,
        last_defect_id INTEGER NOT NULL
    );
    CREATE TABLE IF NOT EXISTS Defects (
        defect_id INTEGER NOT NULL,
        coil_id INTEGER NOT NULL REFERENCES Coils(coil_id),
        coil_side INTEGER NOT NULL,
        defect_length FLOAT NOT NULL,
        defect_width FLOAT NOT NULL,
        PRIMARY KEY (coil_id, defect_id)
    );
    CREATE TABLE IF NOT EXISTS Mapped_Defects (
        mapped_id INTEGER NOT NULL PRIMARY KEY,
        inspection_id INTEGER NOT NULL,
        defect_code INTEGER NOT NULL,
        side_id INTEGER NOT NULL,
        defect_length FLOAT NOT NULL,
        description VARCHAR(255) NOT NULL
    );
    CREATE TABLE IF NOT EXISTS Inspections (
        inspection_id INTEGER NOT NULL PRIMARY KEY,
        main_coil_id VARCHAR(15) NOT NULL,
        coil_thickness FLOAT NOT NULL,
        curr_width FLOAT NOT NULL,
        initial_width FLOAT NOT NULL,
        net_weight FLOAT NOT NULL,
        total_length FLOAT NOT NULL
    );
""")

sql_coil.to_sql('Coils', con, if_exists='append', index=False)
sql_defect.to_sql('Defects', con, if_exists='append', index=False)
sql_inspection.to_sql('Inspections', con, if_exists='append', index=False)
sql_mapped.to_sql('Mapped_Defects', con, if_exists='append', index=False)

# REMOVE THE ZERO's, REPLACE WITH AVG
cur.executescript("""
    UPDATE Coils
    SET coil_thickness = (SELECT ROUND(AVG(coil_thickness), 3) FROM Coils WHERE coil_thickness > 0)
    WHERE coil_thickness = 0;

    UPDATE Coils
    SET coil_weight = (SELECT ROUND(AVG(coil_weight), 1) FROM Coils WHERE coil_weight > 0)
    WHERE coil_weight = 0;
""")

con.commit()
con.close()


