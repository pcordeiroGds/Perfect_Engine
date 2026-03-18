"""Ce module crée les fichiers d'erreurs au format Excel"""

from engine.global_constants import GConstants
from engine.db_connect import Connector

import os
from typing import List
import xlwt  # type: ignore
import pandas as pd 
from engine.log import log_event, timeit
import csv

jobid = 0


def test_filter(data: List) -> List[str]:
    """Filtre les noms de colonne avec un T. 2 tests."""
    res = list(zip(*list(data)))
    return list(filter(lambda x: x.startswith("T_"), res[1]))


def get_sheetname(table, res):
    if len(res) == GConstants.MAX_ERROR_LINES:
        sheetname = table + " (limite %s lignes)" % GConstants.MAX_ERROR_LINES
    else:
        sheetname = table
    return sheetname[:30]

def clear_empty_rows(table):
    emptyRows= []
    for i in range(len(table)):
        if all(value is None or value == "" for value in table[i]):
            emptyRows.append(i)
    return [val for i, val in enumerate(table) if i not in emptyRows]


@timeit
def create_excel(dbname: str) -> List[str]:
    """Fonction principale"""

    with Connector(dbname) as conn:
        tables = conn.get_tables()
        for table in tables:
            cur2 = conn.execute(
                "SELECT * FROM %s LIMIT %s"
                % (table[0], GConstants.MAX_ERROR_LINES)
            )
            res = cur2.fetchall()
            res = clear_empty_rows(res)

            if len(res) > 0:
                bookname = os.path.join(
                    os.path.dirname(dbname),
                    os.path.basename(dbname).split(".")[0]
                    + "_"
                    + table[0]
                    + ".csv",
                )
                with open(bookname, "w", newline='', encoding='utf-8') as f:
                    writer = csv.writer(f, delimiter="|")
                    writer.writerow([item[0] for item in cur2.description])
                    for row in res:
                        writer.writerow(row)


        dc = int(
            conn.execute(
                "SELECT testresult FROM PRECHECK_STRUCTURE_TOTAUX WHERE testname='header_dc'"
            ).fetchone()[0]
        )

        testnames = test_filter(conn.get_table_info("FEC"))
        testnames.sort()

        for test in testnames:
            if dc == 1:
                query = """
                SELECT LineInFile, JournalCode, JournalLib, EcritureNum, EcritureDate, CompteNum, CompteLib,
                       CompAuxNum, CompAuxLib, PieceRef, PieceDate, EcritureLib, Debit, Credit, EcritureLet, DateLet,
                       ValidDate, Montantdevise, Idevise
                       FROM FEC WHERE %s=1 ORDER BY LineInFile LIMIT %s""" % (
                    test,
                    GConstants.MAX_FEC_LINES,
                )
            else:
                query = """
                SELECT LineInFile, JournalCode, JournalLib, EcritureNum, EcritureDate, CompteNum, CompteLib, CompAuxNum,
                       CompAuxLib, PieceRef, PieceDate, EcritureLib, Montant, Sens, EcritureLet, DateLet, ValidDate,
                       Montantdevise, Idevise
                       FROM FEC WHERE %s=1  ORDER BY LineInFile LIMIT %s""" % (
                    test,
                    GConstants.MAX_FEC_LINES,
                )

            conn.execute(
                f"CREATE INDEX IF NOT EXISTS FEC_{test}  ON FEC ({test})"
            )

            res = conn.execute(query).fetchall()
            res = clear_empty_rows(res)

            if len(res) > 0:

                fields = [
                    "Line number",
                    "JournalCode",
                    "JournalLib",
                    "EcritureNum",
                    "EcritureDate",
                    "CompteNum",
                    "CompteLib",
                    "CompAuxNum",
                    "CompAuxLib",
                    "PieceRef",
                    "PieceDate",
                    "EcritureLib",
                ]
                if dc == 1:
                    fields += ["Debit", "Credit"]
                else:
                    fields += ["Montant", "Sens"]
                fields += [
                    "EcritureLet",
                    "DateLet",
                    "ValidDate",
                    "Montantdevise",
                    "Idevise",
                ]

                df = pd.read_excel(
                    GConstants.TEST_LIST_AND_NAMES_FILE, engine="openpyxl"
                )
                dict_test = df.set_index("Référence du test").T.to_dict("list")
                for key, value in dict_test.items():
                    if test == key:
                        bookname = os.path.join(
                            os.path.dirname(dbname),
                            os.path.basename(dbname).split(".")[0]
                            + "_"
                            + value[0]
                            + ".csv",
                        )
                        log_event("Create file: {}".format(bookname), jobid)

                with open(bookname, "w", newline='', encoding='utf-8') as f:
                    writer = csv.writer(f, delimiter="|")
                    writer.writerow(fields)
                    for row in res:
                        writer.writerow(row)

            conn.execute(f"DROP INDEX IF EXISTS FEC_{test}")
    log_event("Fini excel", jobid)
