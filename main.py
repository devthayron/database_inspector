from db_inspecao import DatabaseInspector
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

db = DatabaseInspector(DATABASE_URL)


# print(f'Listar os Schemas: ')
# for schema in db.get_schemas():
#     print(schema)