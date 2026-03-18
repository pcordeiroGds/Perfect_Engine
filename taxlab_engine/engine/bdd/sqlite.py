import os
import sqlite3
from controls.sql_custom_functions.custom_functions import (
    regexp,
    # determine_account_type,
    # determine_account_class,
    # determine_v_libelle_rubrique_numero,
    # determine_v_libelle_rubrique_2059E_excel,
    # determine_v_libelle_rubrique_2059E_other,
    # determine_v_paragraphe_boi_2059E,
    # determine_v_commentaire_2059E_excel,
    # determine_v_commentaire_2059E_other,
    # determine_v_elements_a_analyse_2059E,
    # determine_v_CA_de_reference_2059E,
    # determine_v_code_rubrique_2059E,
    # determine_v_code_rubrique_numero,
    detect_sounds_like,
    determine_v_taux_change,
)
from engine.bdd.sgbd import Sgbd


class Sqlite(Sgbd):
    def connect(self, file):
        return sqlite3.connect(file, check_same_thread=False)

    def create_functions(self):
        self.conn.create_function("regexp", 2, regexp)
        # self.conn.create_function(
        #     "determine_account_type", 2, determine_account_type
        # )
        # self.conn.create_function(
        #     "determine_account_class", 2, determine_account_class
        # )
        # self.conn.create_function(
        #     "determine_v_code_rubrique_numero",
        #     6,
        #     determine_v_code_rubrique_numero,
        # )
        # self.conn.create_function(
        #     "determine_v_libelle_rubrique_numero",
        #     6,
        #     determine_v_libelle_rubrique_numero,
        # )
        # self.conn.create_function(
        #     "determine_v_libelle_rubrique_2059E_excel",
        #     1,
        #     determine_v_libelle_rubrique_2059E_excel,
        # )
        # self.conn.create_function('determine_v_libelle_rubrique_2059E_other', 1, determine_v_libelle_rubrique_2059E_other)
        # self.conn.create_function('determine_v_paragraphe_boi_2059E', 1, determine_v_paragraphe_boi_2059E)
        # self.conn.create_function(
        #     "determine_v_commentaire_2059E_excel",
        #     1,
        #     determine_v_commentaire_2059E_excel,
        # )
        # self.conn.create_function('determine_v_commentaire_2059E_other', 1, determine_v_commentaire_2059E_other)
        # self.conn.create_function('determine_v_elements_a_analyse_2059E', 1, determine_v_elements_a_analyse_2059E)
        # self.conn.create_function('determine_v_CA_de_reference_2059E', 1, determine_v_CA_de_reference_2059E)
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
        if os.path.isfile(file) and "perfect_queue.db" not in file:
            os.remove(file)
            # log_event("Deleting existing DB (%s)" % file, jobid)

    def get_table_info(self, table):
        return self._execute(f'PRAGMA table_info({table})').fetchall()
