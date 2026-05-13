from sqlalchemy import create_engine, inspect

class DatabaseInspector:
    def __init__(self, db_url):
        """
        Inicializa a conexão com o banco de dados e cria um inspector
        para acesso aos metadados do banco de dados.

        Args:
            db_url (str): URL de conexão SQLAlchemy.
        """
        self.engine = create_engine(db_url)
        self.inspector = inspect(self.engine)

    
    def get_schemas(self):
        '''
        Retorna schemas disponíveis no banco.

        Returns:
            list[str]: Lista de nomes de schemas.
        '''
        return self.inspector.get_schema_names()
         

    def get_tables(self,schema):
        '''
        Retorna tabelas de um schema.

        Args:
            schema (str): Nome do schema.

        Returns:
            list[str]: Lista com nomes das tabelas.
        '''
        return self.inspector.get_table_names(schema=schema)


    def get_columns(self,table,schema=None):
        '''
        Retorna colunas de uma tabela.

        Args:
            table (str): Nome da tabela.
            schema (str): Nome do schema.

        Returns:
            list[dict]: Lista com metadados das colunas (nome, tipo, nullable).
        '''
        return self.inspector.get_columns(table_name=table,schema=schema)


    def get_primary_keys(self, table, schema = None):
        '''
        Retorna chave primária da tabela.

        Args:
            table (str): Nome da tabela.
            schema (str | None): Nome do schema.

        Returns:
            dict: Informações da chave primária.
        '''
        return self.inspector.get_pk_constraint(table, schema=schema)


    def get_foreign_keys(self, table, schema = None):
        """

        Retorna chaves estrangeiras da tabela.

        Args:
            table (str): Nome da tabela.
            schema (str | None): Nome do schema.

        Returns:
            list[dict]: Lista de relacionamentos entre tabelas.
        """
        return self.inspector.get_foreign_keys(table, schema=schema)


    def clean_columns(self,columns):
        '''
        Normaliza colunas para formato compatível com JSON.
        '''
        return [
            {
                "name": col["name"],
                "type": str(col["type"]),   
                "nullable": col["nullable"]
            }
            for col in columns
        ]

    def get_full_schema(self):
        '''
        Retorna toda a estrutura do banco de dados de forma hierárquica.

        Returns:
            dict: Estrutura completa do banco organizada por schema → tabelas → colunas e relacionamentos.
        '''

        database = {}

        for schema in self.get_schemas():
            database[schema] = {}

            for table in self.get_tables(schema):

                database[schema][table] = {
                    "columns": self.clean_columns(self.get_columns(table, schema)),
                    "primary_key": self.get_primary_keys(table, schema),
                    "foreign_keys": self.get_foreign_keys(table, schema),
                }

        return database

