import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DB_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://neondb_owner:npg_fyBNjY5EbL4k@ep-frosty-sunset-bdl0zoit-pooler.c-8.us-east-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
)
engine = create_engine(DB_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
