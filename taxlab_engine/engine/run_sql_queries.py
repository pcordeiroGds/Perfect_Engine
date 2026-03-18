"""This script will run all the queries in the SQL directory"""

from engine.db_connect import Connector
import os
import sqlite3
import re
import glob
from typing import List
from engine.log import log_event, timeit

jobid = 0

FILTER_SQL_FILES = (
    "00_pre_check.sql",
    "3_mise_en_forme_suite.sql",
    "4_analyses_comptables.sql",
    "5_analyse_fiscale.sql",
)


@timeit
def run_sql_files(dbname: str) -> List[str]:
    """Executes SQL queries"""
    errors = []
    with Connector(dbname) as conn:
        locales = dict(
            conn.execute(
                "SELECT testname, testresult FROM PRECHECK_STRUCTURE_TOTAUX"
            ).fetchall()
        )
        for root, dirs, files in os.walk("SQL"):  # pylint: disable=W0612
            for eachfile in filter(
                lambda x: x not in FILTER_SQL_FILES, sorted(files)
            ):
                if eachfile not in FILTER_SQL_FILES:
                    errors += launch_sql_file(eachfile, root, conn, locales)
    return errors


regex = re.compile(
    r"^ALTER TABLE FEC ADD COLUMN (\w+) (\w+) DEFAULT (['\w]+) NOT NULL"
)


@timeit
def launch_sql_file(eachfile, root, conn, locales={}):
    errors = []
    if eachfile.endswith(".sql"):
        sqlfile = os.path.join(root, eachfile)
        with open(sqlfile, "r", encoding="utf8") as file:
            log_event("Working process on: {}".format(sqlfile), jobid)
            for linenum, line in enumerate(file):
                if (
                    line.strip() != ""
                    and not line.startswith("--")
                    and not regex.match(line)
                ):
                    errors = execute_sql_line(
                        conn, line, errors, sqlfile, file, linenum + 1, locales
                    )

        conn.commit()
    return errors


@timeit
def execute_sql_line(conn, line, errors, sqlfile, file, linenum, locales={}):
    try:
        conn.execute(line, commit=False, locales=locales)
        # conn.executescript(line, commit=False, locales=locales)
        log_event(
            "Working process on: {}".format(line.rstrip()),
            jobid,
        )
    except sqlite3.Error as err:
        print("ERR\t%s\t%s\t%s" % (sqlfile, line, err))
        errors.append("[%s] Error on line %s : %s" % (file, linenum, err))
        log_event(
            "Error on working process on: {}".format(line),
            jobid,
        )
    return errors


def get_list_alter_columns():
    alters = []
    for file in glob.glob("SQL/*.sql"):
        if file not in ("00_pre_check.sql",):
            with open(file) as fic:
                for row in fic:
                    data = regex.match(row)
                    if data is not None:
                        alters.append((data[1], data[2], data[3]))
    return alters


if __name__ == "__main__":
    import sys

    DB = sys.argv[1]
    run_sql_files(DB)
