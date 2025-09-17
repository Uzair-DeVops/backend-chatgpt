from contextlib import asynccontextmanager
from fastapi import FastAPI

from fastapi.middleware.cors import CORSMiddleware
from .config.database import (
    initialize_database_engine,
)
from .utils.my_logger import get_logger
from .config.my_settings import settings
from fastapi.responses import RedirectResponse

# LIFESPAN
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup event
    await startup_event(app)

    # This is where the app runs (yield)
    yield 

    # Shutdown event
    await shutdown_event(app)

# FASTAPI APP
app = FastAPI(
    version="0.1.0",
    lifespan=lifespan  
)

# CORS MIDDLEWARE
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# STARTUP EVENT
async def startup_event(app: FastAPI):
    get_logger(name="UZAIR").info("🚀 Starting up Data Migration Project...")
    
    # Initialize and store in app.state
    app.state.database_engine = initialize_database_engine()
    
    # Create and migrate database tables
    try:
        from sqlmodel import SQLModel
        from .utils.migration_utils import safe_migrate
        
        # Import models to register them
        from .modules.login_signup.models.user_model import User
        from .modules.chat_management.models.conversation_model import Conversation
        from .modules.chat_management.models.message_model import Message
        
        # List of all models for migration
        models = [User, Conversation, Message]
        
        # Run migrations (will create tables if they don't exist, or update if schema changed)
        safe_migrate(app.state.database_engine, models)
        
        get_logger(name="UZAIR").info("✅ Database tables created/migrated successfully")
    except Exception as e:
        get_logger(name="UZAIR").error(f"❌ Error creating/migrating database tables: {e}")

# INCLUDE ROUTERS
from .modules.login_signup.routes.user_routes import router as auth_router
from .modules.ai.routes.ai_routes import router as ai_router
from .modules.conversation_title.routes.conversation_title_routes import router as conversation_title_router
from .modules.chat_management.routes.conversation_routes import router as conversation_router

app.include_router(auth_router)
app.include_router(ai_router)
app.include_router(conversation_title_router)
app.include_router(conversation_router)


# MOUNT STATIC FILES
from pathlib import Path




# ROOT REDIRECT TO DOCS
@app.get("/")
async def root():
    return RedirectResponse(url="/docs")
# HEALTH CHECK
@app.get("/health")
async def health_check():
    return {"status": "The server is running successfully"}

# SHUTDOWN EVENT
async def shutdown_event(app: FastAPI):
    get_logger(name="UZAIR").info("🛑 Shutting down Data Migration Project...")
    
    # Cleanup - ClickHouse client doesn't need explicit closing
    # The client will be garbage collected automatically
    if hasattr(app.state, 'cartlow_clickhouse_prod_client'):
        get_logger(name="UZAIR").info("✅ ClickHouse client cleanup completed")
