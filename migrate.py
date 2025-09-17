#!/usr/bin/env python3
"""
Simple migration script
Run this to manually migrate your database
"""
import sys
import os

# Add the project root to Python path
project_root = os.path.dirname(__file__)
sys.path.insert(0, project_root)

# Import using the app module
from app.config.database import initialize_database_engine
from app.utils.migration_utils import safe_migrate
from app.modules.login_signup.models.user_model import User

def main():
    """Run database migrations"""
    print("🔄 Starting manual database migration...")
    
    try:
        # Initialize database engine
        engine = initialize_database_engine()
        
        # List of all models
        models = [User]
        
        # Run migrations
        safe_migrate(engine, models)
        
        print("✅ Migration completed successfully!")
        
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
