"""
Simple database migration utilities
"""
from sqlalchemy import inspect
from sqlmodel import SQLModel
from typing import List
import logging

logger = logging.getLogger(__name__)

def table_exists(engine, table_name: str) -> bool:
    """Check if table exists in database"""
    inspector = inspect(engine)
    return inspector.has_table(table_name)

def safe_migrate(engine, models: List):
    """Simple migration that creates tables if they don't exist"""
    logger.info("🔄 Starting database migration...")
    
    try:
        # Check if any tables need to be created
        tables_to_create = []
        for model in models:
            if hasattr(model, '__tablename__'):
                if not table_exists(engine, model.__tablename__):
                    tables_to_create.append(model.__tablename__)
        
        if tables_to_create:
            logger.info(f"Creating tables: {', '.join(tables_to_create)}")
            # Create all tables using SQLModel
            SQLModel.metadata.create_all(engine)
            logger.info("✅ Tables created successfully")
        else:
            logger.info("✅ All tables already exist")
            
    except Exception as e:
        logger.error(f"❌ Migration failed: {e}")
        logger.info("🔄 Falling back to standard table creation...")
        # Fallback to standard SQLModel table creation
        SQLModel.metadata.create_all(engine)
        logger.info("✅ Fallback table creation completed")
