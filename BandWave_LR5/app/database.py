from app.api.database import connection_url
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(connection_url(), pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
