import psycopg2
from engine.bdd.sgbd import Sgbd
import os
import re


class Postgres(Sgbd):
    REGEX_INTEGER = re.compile(
        "(C_Debit|C_Credit|C_Montant|C_Montantdevise|V_RAN|V_MOUVEMENT) INTEGER"
    )

    def initialize(self, file):
        bdd = (
            "fec_"
            + os.path.splitext(os.path.split(file)[-1])[0]
            .replace(" ", "_")
            .lower()
        )
        conn = psycopg2.connect(
            host="localhost", user="postgres", password="XXXXX"
        )
        conn.set_isolation_level(0)
        conn.cursor().execute(f"DROP DATABASE IF EXISTS {bdd}")
        conn.commit()
        conn.cursor().execute(f"CREATE DATABASE {bdd}")
        conn.commit()
        conn.close()

    def connect(self, file):
        bdd = (
            "fec_"
            + os.path.splitext(os.path.split(file)[-1])[0]
            .replace(" ", "_")
            .lower()
        )
        return psycopg2.connect(
            dbname=bdd, host="localhost", user="postgres", password="XXXXX"
        )

    def _execute(self, sql, parameters=None, function="execute", commit=True):
        sql = self.convert_sql_to_postgres(sql)
        return super()._execute(sql, parameters, function, commit)

    @staticmethod
    def convert_sql_to_postgres(sql):
        sql = sql.replace("?", "%s")
        sql = sql.replace("NOT REGEXP", "!~")
        sql = sql.replace("REGEXP", "~")
        sql = sql.replace('"', "'")
        sql = sql.replace("==", "=")
        sql = Postgres.REGEX_INTEGER.sub(r"\1 BIGINT", sql)
        return sql

    def create_functions(self):
        pass

    def get_tables(self):
        return self._execute(
            "SELECT tablename FROM pg_catalog.pg_tables WHERE schemaname != 'pg_catalog' AND schemaname != 'information_schema' AND tablename NOT IN ('fec','precheck_structure_totaux')"
        ).fetchall()

    def get_table_info(self, table):
        return self._execute(
            f"SELECT table_name, column_name, data_type FROM information_schema.columns WHERE table_name = '{table.lower()}'"
        ).fetchall()
