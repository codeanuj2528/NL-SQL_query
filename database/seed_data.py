"""
Seed Data Loader for ClearQuote Database
Loads sample data from the assignment dataset
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.connector import get_connection, create_database_if_not_exists, run_schema

# ============================================
# Sample Data from Assignment
# ============================================

VEHICLE_CARDS_DATA = [
    (1, 'Car', 'Toyota', 'Fortuner', 2019, '2026-01-02'),
    (2, 'Car', 'Hyundai', 'Verna', 2016, '2025-11-08'),
    (3, 'Car', 'Maruti', 'Baleno', 2015, '2026-01-30'),
    (4, 'Car', 'Toyota', 'Corolla', 2023, '2025-11-17'),
    (5, 'Car', 'Toyota', 'Fortuner', 2023, '2025-12-11'),
    (6, 'SUV', 'Hyundai', 'Verna', 2019, '2025-10-22'),
    (7, 'Car', 'Toyota', 'Fortuner', 2021, '2025-12-21'),
    (8, 'Car', 'Kia', 'Seltos', 2020, '2026-01-20'),
    (9, 'SUV', 'Toyota', 'Corolla', 2020, '2025-10-17'),
    (10, 'SUV', 'Kia', 'Seltos', 2022, '2025-11-26'),
    (11, 'SUV', 'Toyota', 'Corolla', 2023, '2025-12-27'),
    (12, 'SUV', 'Maruti', 'Swift', 2016, '2026-01-28'),
    (13, 'SUV', 'Hyundai', 'i20', 2018, '2025-10-15'),
    (14, 'SUV', 'Toyota', 'Camry', 2022, '2025-11-13'),
    (15, 'Car', 'Kia', 'Sonet', 2020, '2026-01-07'),
    (16, 'Car', 'Kia', 'Seltos', 2023, '2025-11-01'),
    (17, 'Car', 'Hyundai', 'Creta', 2021, '2025-12-30'),
    (18, 'Car', 'Maruti', 'Baleno', 2015, '2026-01-04'),
    (19, 'SUV', 'Toyota', 'Camry', 2019, '2026-01-25'),
    (20, 'SUV', 'Hyundai', 'i20', 2022, '2025-12-14'),
    (21, 'Car', 'Honda', 'Amaze', 2017, '2026-01-02'),
    (22, 'SUV', 'Maruti', 'Baleno', 2021, '2025-12-18'),
    (23, 'Car', 'Hyundai', 'Verna', 2022, '2026-01-22'),
    (24, 'Car', 'Toyota', 'Corolla', 2017, '2025-10-24'),
    (25, 'Car', 'Honda', 'Amaze', 2021, '2025-11-18'),
    (26, 'SUV', 'Honda', 'City', 2016, '2025-11-07'),
    (27, 'SUV', 'Maruti', 'Baleno', 2016, '2025-12-27'),
    (28, 'Car', 'Honda', 'Amaze', 2015, '2025-11-02'),
    (29, 'Car', 'Kia', 'Seltos', 2019, '2025-10-18'),
    (30, 'Car', 'Maruti', 'Swift', 2020, '2025-10-28'),
    (31, 'Car', 'Hyundai', 'Verna', 2020, '2025-12-02'),
    (32, 'Car', 'Toyota', 'Camry', 2019, '2026-01-03'),
    (33, 'Car', 'Toyota', 'Fortuner', 2016, '2026-01-23'),
    (34, 'Car', 'Honda', 'City', 2017, '2025-11-10'),
    (35, 'Car', 'Honda', 'Amaze', 2023, '2025-10-14'),
    (36, 'SUV', 'Maruti', 'Swift', 2023, '2025-10-29'),
    (37, 'SUV', 'Hyundai', 'Creta', 2020, '2025-12-08'),
    (38, 'SUV', 'Maruti', 'Swift', 2018, '2026-01-05'),
    (39, 'SUV', 'Toyota', 'Corolla', 2023, '2026-01-04'),
    (40, 'Car', 'Maruti', 'Swift', 2016, '2025-11-04'),
    (41, 'Car', 'Toyota', 'Corolla', 2015, '2025-10-15'),
    (42, 'Car', 'Kia', 'Seltos', 2019, '2025-11-09'),
    (43, 'Car', 'Honda', 'City', 2022, '2026-01-02'),
    (44, 'SUV', 'Honda', 'City', 2016, '2026-01-21'),
    (45, 'SUV', 'Honda', 'Amaze', 2021, '2025-12-05'),
    (46, 'Car', 'Toyota', 'Corolla', 2021, '2025-11-01'),
    (47, 'Car', 'Kia', 'Seltos', 2018, '2026-01-09'),
    (48, 'SUV', 'Maruti', 'Swift', 2021, '2026-01-10'),
    (49, 'SUV', 'Kia', 'Seltos', 2016, '2025-12-08'),
    (50, 'Car', 'Maruti', 'Swift', 2023, '2025-10-18'),
    (51, 'Car', 'Toyota', 'Corolla', 2017, '2025-12-12'),
    (52, 'SUV', 'Honda', 'City', 2021, '2025-10-10'),
    (53, 'Car', 'Toyota', 'Camry', 2015, '2025-12-15'),
    (54, 'SUV', 'Kia', 'Sonet', 2021, '2025-11-05'),
    (55, 'SUV', 'Maruti', 'Swift', 2018, '2025-12-27'),
    (56, 'Car', 'Hyundai', 'Verna', 2023, '2026-01-26'),
    (57, 'Car', 'Kia', 'Seltos', 2022, '2025-11-30'),
    (58, 'Car', 'Maruti', 'Swift', 2023, '2026-01-23'),
    (59, 'Car', 'Hyundai', 'Verna', 2016, '2025-11-08'),
    (60, 'SUV', 'Hyundai', 'i20', 2018, '2025-11-20'),
    (61, 'Car', 'Maruti', 'Swift', 2021, '2025-11-10'),
    (62, 'SUV', 'Maruti', 'Baleno', 2018, '2025-11-09'),
    (63, 'Car', 'Kia', 'Sonet', 2021, '2026-01-17'),
    (64, 'SUV', 'Kia', 'Sonet', 2016, '2026-02-01'),
    (65, 'Car', 'Honda', 'City', 2023, '2026-01-06'),
    (66, 'SUV', 'Maruti', 'Swift', 2020, '2025-10-13'),
    (67, 'Car', 'Toyota', 'Camry', 2019, '2026-01-13'),
    (68, 'SUV', 'Honda', 'City', 2023, '2025-12-26'),
    (69, 'Car', 'Toyota', 'Camry', 2016, '2025-10-12'),
    (70, 'Car', 'Toyota', 'Camry', 2019, '2025-11-17'),
    (71, 'SUV', 'Hyundai', 'i20', 2019, '2025-11-30'),
    (72, 'SUV', 'Honda', 'City', 2016, '2025-11-13'),
    (73, 'SUV', 'Honda', 'City', 2015, '2025-12-22'),
    (74, 'SUV', 'Hyundai', 'i20', 2022, '2025-11-24'),
    (75, 'Car', 'Honda', 'City', 2016, '2025-10-05'),
    (76, 'Car', 'Hyundai', 'Creta', 2023, '2026-01-15'),
    (77, 'Car', 'Honda', 'City', 2019, '2025-12-18'),
    (78, 'SUV', 'Toyota', 'Corolla', 2018, '2025-11-09'),
    (79, 'SUV', 'Toyota', 'Fortuner', 2021, '2025-11-15'),
    (80, 'Car', 'Hyundai', 'i20', 2017, '2025-10-13'),
    (81, 'Car', 'Honda', 'City', 2020, '2025-10-25'),
    (82, 'Car', 'Honda', 'Amaze', 2017, '2025-10-25'),
    (83, 'SUV', 'Toyota', 'Corolla', 2022, '2026-01-05'),
    (84, 'SUV', 'Hyundai', 'Creta', 2019, '2025-10-20'),
    (85, 'Car', 'Hyundai', 'i20', 2018, '2025-12-13'),
    (86, 'SUV', 'Kia', 'Seltos', 2019, '2025-12-20'),
    (87, 'SUV', 'Maruti', 'Baleno', 2015, '2026-01-19'),
    (88, 'Car', 'Kia', 'Sonet', 2015, '2026-01-20'),
    (89, 'SUV', 'Maruti', 'Baleno', 2020, '2025-12-09'),
    (90, 'Car', 'Maruti', 'Baleno', 2018, '2026-01-01'),
    (91, 'SUV', 'Toyota', 'Corolla', 2023, '2025-10-07'),
    (92, 'Car', 'Maruti', 'Baleno', 2021, '2026-01-25'),
    (93, 'SUV', 'Kia', 'Seltos', 2019, '2025-11-30'),
    (94, 'SUV', 'Kia', 'Sonet', 2021, '2025-11-05'),
    (95, 'Car', 'Kia', 'Seltos', 2021, '2025-11-09'),
    (96, 'Car', 'Honda', 'Amaze', 2021, '2025-11-24'),
    (97, 'SUV', 'Toyota', 'Camry', 2018, '2025-12-09'),
    (98, 'SUV', 'Maruti', 'Baleno', 2022, '2025-12-08'),
    (99, 'SUV', 'Hyundai', 'Verna', 2017, '2025-11-10'),
    (100, 'SUV', 'Toyota', 'Fortuner', 2020, '2026-01-22'),
]

DAMAGE_DETECTIONS_DATA = [
    (1, 1, 'door_left', 'dent', 'minor', 0.66, '2026-01-28'),
    (2, 2, 'door_right', 'scratch', 'minor', 0.78, '2025-11-14'),
    (3, 3, 'rear_bumper', 'scratch', 'severe', 0.75, '2025-12-13'),
    (4, 3, 'rear_bumper', 'dent', 'severe', 0.87, '2026-01-20'),
    (5, 3, 'door_right', 'dent', 'minor', 0.91, '2025-11-05'),
    (6, 4, 'door_right', 'dent', 'severe', 0.70, '2026-01-18'),
    (7, 4, 'door_right', 'dent', 'moderate', 0.86, '2025-11-23'),
    (8, 4, 'bonnet', 'crack', 'moderate', 0.84, '2025-11-30'),
    (9, 5, 'bonnet', 'crack', 'minor', 0.89, '2025-12-04'),
    (10, 5, 'door_right', 'crack', 'minor', 0.93, '2025-12-29'),
    (11, 6, 'door_right', 'scratch', 'minor', 0.71, '2026-01-24'),
    (12, 6, 'door_left', 'dent', 'moderate', 0.73, '2025-11-25'),
    # Adding more sample damage detections
    (13, 7, 'rear_bumper', 'dent', 'severe', 0.82, '2026-01-15'),
    (14, 8, 'front_bumper', 'scratch', 'minor', 0.88, '2026-01-22'),
    (15, 9, 'bonnet', 'dent', 'moderate', 0.79, '2025-12-20'),
    (16, 10, 'door_left', 'crack', 'severe', 0.91, '2025-12-01'),
    (17, 11, 'rear_bumper', 'scratch', 'moderate', 0.85, '2026-01-10'),
    (18, 12, 'front_bumper', 'dent', 'minor', 0.72, '2026-01-29'),
    (19, 13, 'door_right', 'scratch', 'severe', 0.94, '2025-12-18'),
    (20, 14, 'bonnet', 'crack', 'moderate', 0.81, '2025-12-25'),
    (21, 15, 'rear_bumper', 'dent', 'minor', 0.76, '2026-01-08'),
    (22, 16, 'front_bumper', 'scratch', 'severe', 0.89, '2025-11-05'),
    (23, 17, 'door_left', 'dent', 'moderate', 0.83, '2026-01-01'),
    (24, 18, 'rear_bumper', 'crack', 'minor', 0.77, '2026-01-05'),
    (25, 19, 'front_bumper', 'dent', 'severe', 0.92, '2026-01-26'),
    (26, 20, 'bonnet', 'scratch', 'moderate', 0.80, '2026-02-01'),
]

REPAIRS_DATA = [
    (1, 1, 'bonnet', 'repair', 9193, False, '2026-01-15'),
    (2, 2, 'rear_bumper', 'paint', 42498, True, '2025-12-27'),
    (3, 3, 'door_left', 'paint', 12268, False, '2026-01-25'),
    (4, 3, 'front_bumper', 'paint', 41996, False, '2025-12-23'),
    (5, 4, 'bonnet', 'replace', 11375, False, '2026-01-01'),
    (6, 5, 'door_left', 'paint', 4194, True, '2025-12-04'),
    (7, 7, 'rear_bumper', 'replace', 34868, True, '2026-01-24'),
    (8, 9, 'bonnet', 'repair', 9628, True, '2025-12-22'),
    (9, 10, 'rear_bumper', 'repair', 43503, False, '2026-01-24'),
    (10, 13, 'rear_bumper', 'repair', 43942, False, '2026-01-31'),
    (11, 13, 'door_left', 'repair', 29926, True, '2026-01-05'),
    (12, 14, 'door_right', 'replace', 21673, True, '2026-01-14'),
    (13, 14, 'rear_bumper', 'paint', 33737, False, '2026-01-04'),
    (14, 15, 'bonnet', 'repair', 28026, False, '2026-01-23'),
    (15, 17, 'door_left', 'replace', 12070, False, '2025-12-09'),
    (16, 17, 'bonnet', 'replace', 27327, True, '2026-01-15'),
    (17, 20, 'bonnet', 'replace', 32446, False, '2026-01-28'),
    (18, 22, 'front_bumper', 'paint', 25910, True, '2026-01-08'),
    (19, 23, 'rear_bumper', 'paint', 27507, True, '2026-01-10'),
    (20, 23, 'front_bumper', 'paint', 17715, True, '2025-12-11'),
    # Adding more repairs
    (21, 24, 'door_right', 'repair', 15500, True, '2025-12-15'),
    (22, 25, 'rear_bumper', 'replace', 38000, False, '2025-12-10'),
    (23, 26, 'front_bumper', 'paint', 22000, True, '2025-12-25'),
    (24, 27, 'bonnet', 'repair', 8500, True, '2025-12-28'),
    (25, 28, 'door_left', 'replace', 45000, False, '2026-01-18'),
]

QUOTES_DATA = [
    (1, 1, 44483, 'INR', '2026-01-01'),
    (2, 2, 31305, 'INR', '2026-01-01'),
    (3, 3, 7638, 'INR', '2026-01-31'),
    (4, 4, 7550, 'INR', '2026-01-25'),
    (5, 5, 51765, 'INR', '2026-01-12'),
    (6, 6, 57688, 'INR', '2026-01-03'),
    (7, 7, 39034, 'INR', '2026-01-04'),
    (8, 8, 14760, 'INR', '2025-12-26'),
    (9, 9, 38784, 'INR', '2026-01-25'),
    (10, 10, 26493, 'INR', '2025-12-05'),
    (11, 11, 45178, 'INR', '2026-01-13'),
    (12, 12, 15649, 'INR', '2026-01-08'),
    (13, 13, 45402, 'INR', '2025-12-17'),
    (14, 14, 24610, 'INR', '2025-12-27'),
    (15, 15, 27044, 'INR', '2026-01-01'),
    (16, 16, 59282, 'INR', '2026-01-01'),
    (17, 17, 39887, 'INR', '2026-01-02'),
    (18, 18, 51447, 'INR', '2025-12-28'),
    (19, 19, 24647, 'INR', '2026-01-03'),
    (20, 20, 58460, 'INR', '2026-02-01'),
    (21, 21, 29140, 'INR', '2026-01-12'),
    (22, 22, 49158, 'INR', '2026-01-26'),
    (23, 23, 32298, 'INR', '2025-12-27'),
    (24, 24, 25163, 'INR', '2025-12-14'),
    (25, 25, 52534, 'INR', '2025-12-09'),
    (26, 26, 50091, 'INR', '2025-12-24'),
    (27, 27, 6746, 'INR', '2025-12-26'),
    (28, 28, 36102, 'INR', '2026-01-17'),
    (29, 29, 47964, 'INR', '2025-12-14'),
    (30, 30, 55866, 'INR', '2025-12-27'),
    (31, 31, 42855, 'INR', '2026-01-19'),
    (32, 32, 52277, 'INR', '2026-01-30'),
    (33, 33, 43241, 'INR', '2026-01-03'),
    (34, 34, 16174, 'INR', '2025-12-31'),
    (35, 35, 46223, 'INR', '2025-12-18'),
    (36, 36, 45615, 'INR', '2025-12-15'),
    (37, 37, 29916, 'INR', '2026-01-24'),
    (38, 38, 58848, 'INR', '2025-12-21'),
    (39, 39, 20872, 'INR', '2026-01-31'),
    (40, 40, 42523, 'INR', '2025-12-04'),
    (41, 41, 50909, 'INR', '2026-01-26'),
    (42, 42, 17503, 'INR', '2026-02-01'),
    (43, 43, 33903, 'INR', '2026-01-13'),
    (44, 44, 32445, 'INR', '2026-01-24'),
    (45, 45, 32063, 'INR', '2025-12-20'),
    (46, 46, 18362, 'INR', '2026-01-07'),
    (47, 47, 37887, 'INR', '2025-12-15'),
    (48, 48, 45073, 'INR', '2025-12-06'),
    (49, 49, 35907, 'INR', '2025-12-09'),
    (50, 50, 53223, 'INR', '2025-12-18'),
]


def seed_all_data():
    """Insert all sample data into the database"""
    print("🌱 Starting data seeding...")
    
    with get_connection() as conn:
        with conn.cursor() as cur:
            try:
                # Clear existing data
                cur.execute("TRUNCATE TABLE quotes, repairs, damage_detections, vehicle_cards RESTART IDENTITY CASCADE")
                
                # Insert vehicle cards
                for row in VEHICLE_CARDS_DATA:
                    cur.execute("""
                        INSERT INTO vehicle_cards (card_id, vehicle_type, manufacturer, model, manufacture_year, created_at)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """, row)
                print(f"  ✅ Inserted {len(VEHICLE_CARDS_DATA)} vehicle cards")
                
                # Insert damage detections
                for row in DAMAGE_DETECTIONS_DATA:
                    cur.execute("""
                        INSERT INTO damage_detections (damage_id, card_id, panel_name, damage_type, severity, confidence, detected_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """, row)
                print(f"  ✅ Inserted {len(DAMAGE_DETECTIONS_DATA)} damage detections")
                
                # Insert repairs
                for row in REPAIRS_DATA:
                    cur.execute("""
                        INSERT INTO repairs (repair_id, card_id, panel_name, repair_action, repair_cost, approved, created_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """, row)
                print(f"  ✅ Inserted {len(REPAIRS_DATA)} repairs")
                
                # Insert quotes
                for row in QUOTES_DATA:
                    cur.execute("""
                        INSERT INTO quotes (quote_id, card_id, total_estimated_cost, currency, generated_at)
                        VALUES (%s, %s, %s, %s, %s)
                    """, row)
                print(f"  ✅ Inserted {len(QUOTES_DATA)} quotes")
                
                conn.commit()
                print("\n🎉 All data seeded successfully!")
                return True
                
            except Exception as e:
                conn.rollback()
                print(f"❌ Error seeding data: {e}")
                return False


if __name__ == "__main__":
    print("=" * 50)
    print("ClearQuote Database Setup")
    print("=" * 50)
    
    # Step 1: Create database
    print("\n1️⃣ Creating database...")
    create_database_if_not_exists()
    
    # Step 2: Create schema
    print("\n2️⃣ Creating tables...")
    run_schema()
    
    # Step 3: Seed data
    print("\n3️⃣ Seeding data...")
    seed_all_data()
    
    print("\n" + "=" * 50)
    print("✅ Database setup complete!")
    print("=" * 50)
