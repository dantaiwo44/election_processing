import sqlite3
import os
import re


DB_FILE = "inec_data.db"
SQL_SCRIPT = "bincom_test.sql"


def init_db():
    if os.path.exists(DB_FILE):
        print("Database already exists.")
        return

    print("Cleaning and Initializing database...")
    conn = sqlite3.connect(DB_FILE)
    
    # Define keywords that SQLite doesn't want to see at the start of a line
    forbidden_starts = ("SET", "START TRANSACTION", "COMMIT", "ALTER TABLE", "/*")

    try:
        with open(SQL_SCRIPT, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        cleaned_lines = []
        for line in lines:
            stripped = line.strip()
            
            # 1. Skip empty lines or MySQL comments
            if not stripped or stripped.startswith("#") or stripped.startswith("--"):
                continue
            
            # 2. Skip forbidden MySQL commands
            if stripped.upper().startswith(forbidden_starts):
                continue

            # 3. Clean up the line itself
            # Remove backticks (`)
            line = line.replace("`", "")
            # Remove AUTO_INCREMENT (SQLite handles this via INTEGER PRIMARY KEY)
            line = line.replace("AUTO_INCREMENT", "")
            # Remove MySQL Engine/Charset details at end of CREATE TABLE
            line = re.sub(r'ENGINE=[^;]+', '', line, flags=re.IGNORECASE)
            # Remove character set definitions on columns
            line = re.sub(r'CHARACTER SET [^ ]+', '', line, flags=re.IGNORECASE)

            cleaned_lines.append(line)

        # Join the cleaned lines back into one string
        clean_sql = "".join(cleaned_lines)

        cursor = conn.cursor()
        # executescript will run the whole cleaned block
        cursor.executescript(clean_sql)
        conn.commit()
        print("Database successfully populated!")

    except Exception as e:
        print(f"Failed to initialize: {e}")
    finally:
        conn.close()

# Run when the script is imported
# init_db()


# pu > ward > lga > state(default=Delta)

def insert_lga_result(lga_name: str, pu_id: int, party: str, score: int, 
                      user: str = " ", date_entered: str = "CURRENT_TIMESTAMP",
                      user_ip_address: str = "192.168.1.101"):
    """
    Inserts a single row into the lga_results table.
    """
    query = """
        INSERT INTO announced_lga_results (lga_name, polling_unit_uniqueid, 
        party_abbreviation, party_score, 
        date_entered, entered_by, user_ip_address)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """
    # `result_id`, `polling_unit_uniqueid`, `party_abbreviation`, 
    # `party_score`, `entered_by_user`, `date_entered`, 
    # `user_ip_address`
    try:
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute(query, (lga_name, pu_id, party, score, date_entered, user, user_ip_address))
            conn.commit()
            return True
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return False


def insert_new_pu_with_results(pu_data: dict, party_scores: dict):
    """
    pu_data: dict containing name, number, lga_id, ward_id, etc.
    party_scores: dict like {"APC": 100, "PDP": 85}
    """
    try:
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            
            # 1. Insert the Polling Unit details
            # uniqueid is usually autoincrement, so we omit it
            pu_query = """
                INSERT INTO polling_unit (
                    polling_unit_id, ward_id, lga_id, 
                    polling_unit_number, polling_unit_name, 
                    polling_unit_description, lat, long, entered_by_user
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            cursor.execute(pu_query, (
                pu_data['pu_id'], pu_data['ward_id'], pu_data['lga_id'],
                pu_data['pu_number'], pu_data['pu_name'], 
                pu_data['description'], pu_data['lat'], pu_data['long'], 
                pu_data['user']
            ))
            
            # Get the uniqueid that was just generated
            new_unique_id = cursor.lastrowid
            
            # 2. Insert results for each party
            result_query = """
                INSERT INTO announced_pu_results (
                    polling_unit_uniqueid, party_abbreviation, 
                    party_score, entered_by_user, date_entered
                ) VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            """
            
            for party, score in party_scores.items():
                cursor.execute(result_query, (new_unique_id, party, score, pu_data['user']))
            
            conn.commit()
            return True
    except sqlite3.Error as e:
        print(f"Error: {e}")
        return False