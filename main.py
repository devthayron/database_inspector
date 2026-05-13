from db_inspeção import DatabaseInspector
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

db = DatabaseInspector(DATABASE_URL)