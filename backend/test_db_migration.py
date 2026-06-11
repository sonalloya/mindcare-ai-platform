import os
import sys
sys.path.insert(0, os.path.abspath('.'))
from database import initialize_database, execute_query

print("Initializing DB...")
success = initialize_database()
print(f"DB initialized: {success}")

tables = execute_query("SELECT name FROM sqlite_master WHERE type='table';")
print("Tables in DB:", [t['name'] for t in tables])
