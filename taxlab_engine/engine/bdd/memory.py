import os
import sqlite3
from controls.sql_custom_functions.custom_functions import (
    regexp,
    detect_sounds_like,
    determine_v_taux_change,
)
from engine.bdd.sgbd import Sgbd


class Memory(Sgbd):
    def connect(self, file):
        return sqlite3.connect(":memory:", check_same_thread=False)

    def create_functions(self):
        self.conn.create_function("regexp", 2, regexp)
        self.conn.create_function("detect_sounds_like", 1, detect_sounds_like)
        self.conn.create_function(
            "determine_v_taux_change", 1, determine_v_taux_change
        )

    def get_tables(self):
        return self.conn.execute(
            "SELECT name FROM SQLITE_MASTER WHERE name<>'FEC' AND "
            "name NOT LIKE '%PRECHECK_STRUCTURE_TOTAUX%' AND type='table'"
        ).fetchall()

    def initialize(self, file):
        pass

    def get_table_info(self, table):
        return self._execute(f"PRAGMA table_info({table})").fetchall()
