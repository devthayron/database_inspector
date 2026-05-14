import streamlit as st
import pandas as pd
from dotenv import load_dotenv
import os
from db_inspecao import DatabaseInspector
import json

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

db = DatabaseInspector(DATABASE_URL)

st.title("Análise do banco de dados ")


schemas = db.get_schemas() or []
if not schemas:
    st.warning("Nenhum schema encontrado.")
    st.stop()

schema = st.selectbox("Schema", schemas)


tabelas = db.get_tables(schema=schema) or []

if not tabelas:
    st.warning("Nenhuma tabela encontrada nesse schema.")
    st.stop()

tabela = st.selectbox("Tabela", tabelas)


if tabela:

    # Tabela com as estruturas do banco de dados
    with st.expander("Estrutura da tabela"):

        colunas = db.get_columns(tabela, schema=schema) or []
        pks = db.get_primary_keys(tabela, schema=schema) or {}
        fks = db.get_foreign_keys(tabela, schema=schema) or []

        pk_cols = pks.get("constrained_columns", [])
        fk_map = {}
        for fk in fks:
            constrained = fk.get("constrained_columns", [])
            referred = fk.get("referred_table")

            if constrained and referred:
                for col in constrained:
                    fk_map[col] = referred

        df_estrutura = pd.DataFrame([
            {
                "Coluna": col["name"],
                "Tipo": str(col["type"]),
                "PK": "✓" if col["name"] in pk_cols else "",
                "FK": fk_map.get(col["name"], "")
            }
            for col in colunas
        ])

        st.dataframe(df_estrutura, use_container_width=True, hide_index=True)


    # Tabela com os dados do banco de dados
    with st.expander("Dados da tabela"):
        query = f'SELECT * FROM "{schema}"."{tabela}" LIMIT 50'
        df = pd.read_sql(query, db.engine)
        st.dataframe(df, use_container_width=True)


    # Exportação JSON das estrutura completa do banco de dados
    st.divider()
    st.subheader("Exportação do Banco Completo")

    def gerar_json():
        return json.dumps(
            db.get_full_schema(),
            indent=2,
            ensure_ascii=False
        )

    st.download_button(
        label="Baixar estrutura completa do banco (JSON)",
        data=gerar_json,
        file_name="database_schema.json",
        mime="application/json"
    )