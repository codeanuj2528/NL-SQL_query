"""
CSV Data Loader for ClearQuote Database
Loads data from the actual Excel-exported CSV files
"""
import sys
import os
from datetime import datetime

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)


def parse_date(date_str):
    """Parse date from various formats"""
    if not date_str or date_str.strip() == '':
        return datetime.now().date()
    try:
        for fmt in ["%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%m/%d/%Y"]:
            try:
                return datetime.strptime(date_str.strip(), fmt).date()
            except ValueError:
                continue
        return datetime.now().date()
    except Exception:
        return datetime.now().date()


def parse_bool(val):
    """Parse boolean from various formats"""
    if isinstance(val, bool):
        return val
    if isinstance(val, str):
        return val.strip().upper() in ('TRUE', 'YES', '1', 'T')
    return bool(val)


def load_csv_file(filepath):
    """Load data from a CSV file"""
    import csv
    
    if not os.path.exists(filepath):
        print(f"[WARNING] File not found: {filepath}")
        return []
    
    data = []
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            cleaned_row = {k.strip(): v.strip() if v else '' for k, v in row.items()}
            data.append(cleaned_row)
    
    print(f"[OK] Loaded {len(data)} rows from {os.path.basename(filepath)}")
    return data


def seed_from_csv():
    """Load all data from CSV files into database"""
    from database.connector import get_connection, create_database_if_not_exists, run_schema
    
    print("=" * 60)
    print("ClearQuote CSV Data Loader")
    print("=" * 60)
    
    csv_files = {
        'vehicle_cards': os.path.join(project_root, 'ClearQuote Sample Dataset.xlsx - vehicle_cards.csv'),
        'damage_detections': os.path.join(project_root, 'ClearQuote Sample Dataset.xlsx - damage_detections.csv'),
        'repairs': os.path.join(project_root, 'ClearQuote Sample Dataset.xlsx - repairs.csv'),
        'quotes': os.path.join(project_root, 'ClearQuote Sample Dataset.xlsx - quotes.csv'),
    }
    
    missing_files = []
    for name, filepath in csv_files.items():
        if not os.path.exists(filepath):
            missing_files.append(name)
    
    if missing_files:
        print(f"\n[ERROR] Missing CSV files: {missing_files}")
        print("\nPlease ensure these files exist in the project directory:")
        for name, filepath in csv_files.items():
            status = "[OK]" if os.path.exists(filepath) else "[MISSING]"
            print(f"  {status} {os.path.basename(filepath)}")
        return False
    
    print("\n1. Setting up database...")
    try:
        create_database_if_not_exists()
        run_schema()
        print("[OK] Database and tables ready!")
    except Exception as e:
        print(f"[ERROR] Database setup failed: {e}")
        return False
    
    print("\n2. Loading CSV files...")
    vehicle_cards = load_csv_file(csv_files['vehicle_cards'])
    damage_detections = load_csv_file(csv_files['damage_detections'])
    repairs = load_csv_file(csv_files['repairs'])
    quotes = load_csv_file(csv_files['quotes'])
    
    print("\n3. Inserting data into database...")
    
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("TRUNCATE TABLE quotes, repairs, damage_detections, vehicle_cards RESTART IDENTITY CASCADE")
                
                for row in vehicle_cards:
                    cur.execute("""
                        INSERT INTO vehicle_cards (card_id, vehicle_type, manufacturer, model, manufacture_year, created_at)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """, (
                        int(row.get('card_id', 0)),
                        row.get('vehicle_type', 'Car'),
                        row.get('manufacturer', ''),
                        row.get('model', ''),
                        int(row.get('manufacture_year', 2020)),
                        parse_date(row.get('created_at'))
                    ))
                print(f"  [OK] Inserted {len(vehicle_cards)} vehicle cards")
                
                for row in damage_detections:
                    cur.execute("""
                        INSERT INTO damage_detections (damage_id, card_id, panel_name, damage_type, severity, confidence, detected_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """, (
                        int(row.get('damage_id', 0)),
                        int(row.get('card_id', 0)),
                        row.get('panel_name', ''),
                        row.get('damage_type', ''),
                        row.get('severity', ''),
                        float(row.get('confidence', 0)),
                        parse_date(row.get('detected_at'))
                    ))
                print(f"  [OK] Inserted {len(damage_detections)} damage detections")
                
                for row in repairs:
                    cur.execute("""
                        INSERT INTO repairs (repair_id, card_id, panel_name, repair_action, repair_cost, approved, created_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """, (
                        int(row.get('repair_id', 0)),
                        int(row.get('card_id', 0)),
                        row.get('panel_name', ''),
                        row.get('repair_action', ''),
                        float(row.get('repair_cost', 0)),
                        parse_bool(row.get('approved', 'FALSE')),
                        parse_date(row.get('created_at'))
                    ))
                print(f"  [OK] Inserted {len(repairs)} repairs")
                
                for row in quotes:
                    cur.execute("""
                        INSERT INTO quotes (quote_id, card_id, total_estimated_cost, currency, generated_at)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (
                        int(row.get('quote_id', 0)),
                        int(row.get('card_id', 0)),
                        float(row.get('total_estimated_cost', 0)),
                        row.get('currency', 'INR'),
                        parse_date(row.get('generated_at'))
                    ))
                print(f"  [OK] Inserted {len(quotes)} quotes")
                
                conn.commit()
                
                print("\n" + "=" * 60)
                print("All data loaded successfully!")
                print("=" * 60)
                print(f"\nTotal records:")
                print(f"  - Vehicles:         {len(vehicle_cards)}")
                print(f"  - Damages:          {len(damage_detections)}")
                print(f"  - Repairs:          {len(repairs)}")
                print(f"  - Quotes:           {len(quotes)}")
                print(f"\nRun 'streamlit run app.py' to start the application!")
                
                return True
                
    except Exception as e:
        print(f"\n[ERROR] Error inserting data: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    seed_from_csv()
