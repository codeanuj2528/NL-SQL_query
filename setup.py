"""
One-Click Setup Script for ClearQuote NL-SQL System
Run this script to setup the entire system
"""
import subprocess
import sys
import os

def run_command(cmd, description):
    """Run a command and handle errors"""
    print(f"\n{'='*50}")
    print(f"🔄 {description}")
    print('='*50)
    
    result = subprocess.run(cmd, shell=True, capture_output=False)
    
    if result.returncode != 0:
        print(f"⚠️ Warning: {description} had issues")
        return False
    
    print(f"✅ {description} - Done!")
    return True


def main():
    print("""
    ╔══════════════════════════════════════════════════════╗
    ║  🚗 ClearQuote NL-SQL System Setup                   ║
    ║  One-Click Installation                              ║
    ╚══════════════════════════════════════════════════════╝
    """)
    
    # Get the project directory
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)
    
    # Step 1: Install Python dependencies
    run_command(
        f'"{sys.executable}" -m pip install -r requirements.txt',
        "Installing Python dependencies"
    )
    
    # Step 2: Setup database
    print("\n" + "="*50)
    print("🗄️ Setting up database...")
    print("="*50)
    
    try:
        from database.seed_data import seed_all_data
        from database.connector import create_database_if_not_exists, run_schema
        
        print("1️⃣ Creating database...")
        create_database_if_not_exists()
        
        print("2️⃣ Creating tables...")
        run_schema()
        
        print("3️⃣ Seeding data...")
        seed_all_data()
        
        print("✅ Database setup complete!")
        
    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        print("\n⚠️ Please ensure PostgreSQL is running and check your .env file")
        return
    
    # Step 3: Test the system
    print("\n" + "="*50)
    print("🧪 Testing NL→SQL Engine...")
    print("="*50)
    
    try:
        from engine import create_engine
        engine = create_engine()
        
        result = engine.generate_sql("What is the total number of vehicles?")
        if result.get("sql"):
            print(f"✅ Engine working! Generated SQL: {result['sql'][:50]}...")
        else:
            print("⚠️ Engine test returned no SQL")
            
    except Exception as e:
        print(f"⚠️ Engine test failed: {e}")
    
    # Done!
    print("""
    ╔══════════════════════════════════════════════════════╗
    ║  ✅ Setup Complete!                                  ║
    ╠══════════════════════════════════════════════════════╣
    ║  To start the application, run:                      ║
    ║                                                      ║
    ║    streamlit run app.py                              ║
    ║                                                      ║
    ║  Then open http://localhost:8501 in your browser     ║
    ╚══════════════════════════════════════════════════════╝
    """)


if __name__ == "__main__":
    main()
