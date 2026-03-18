#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Imports the FEC into SQLite"""

from controls.check_file_structure import find_encoding
from engine.parameters import retrieve_queue, store_parameters
from controls.check_filename import is_filename_valid
from engine.global_constants import GConstants
import os
from typing import Dict

from controls.cit.check_tax_return import CheckTaxReturn
from controls.check_header import CheckHeader

# from controls.cit.convert_tax_return_edi import ConvertTaxReturnEDI
from engine.line_import import LineImport
from engine.run_sql_queries import (
    run_sql_files,
    launch_sql_file,
    get_list_alter_columns,
)
from engine.json2connect import ConnectJSONtoReport
from controls.generate_precheck import PrecheckJSON
from engine.export_excel import create_excel
from engine.db_connect import Connector
from engine.log import log_event, timeit, FileLog
import csv
import pandas as pd
import sqlite3

jobid = 0


def initialize_db(dbname):
    with Connector(dbname) as conn:
        additional_fields = ", ".join(
            f"{field} {typefield} DEFAULT {default} NOT NULL"
            for field, typefield, default in get_list_alter_columns()
        )
        conn.execute("DROP TABLE IF EXISTS FEC")
        conn.execute(
            f"""CREATE TABLE FEC (LineInFile INTEGER NOT NULL,
                    JournalCode TEXT NOT NULL, JournalLib TEXT NOT NULL,
                    EcritureNum TEXT NOT NULL, EcritureDate TEXT NOT NULL,
                    CompteNum TEXT NOT NULL, CompteLib TEXT NOT NULL,
                    CompAuxNum TEXT NOT NULL, CompAuxLib TEXT NOT NULL,
                    PieceRef TEXT NOT NULL, PieceDate TEXT NOT NULL,
                    EcritureLib TEXT NOT NULL, Debit TEXT NOT NULL,
                    Credit TEXT NOT NULL, Montant TEXT NOT NULL,
                    Sens TEXT NOT NULL, EcritureLet TEXT NOT NULL,
                    DateLet TEXT NOT NULL, ValidDate TEXT NOT NULL,
                    Montantdevise TEXT NOT NULL, Idevise TEXT NOT NULL,
                    C_Debit INTEGER NOT NULL, C_Credit INTEGER NOT NULL,
                    C_Montant INTEGER NOT NULL, C_Montantdevise INTEGER NOT NULL,
                    C_EcritureDate TEXT NOT NULL, C_PieceDate TEXT NOT NULL,
                    C_DateLet TEXT NOT NULL, C_ValidDate TEXT NOT NULL,
                    Encoding INTEGER NOT NULL, Eol INTEGER NOT NULL,
                    FieldCount INTEGER NOT NULL,
                    EmptyLine INTEGER NOT NULL,
                    LineLength INTEGER NOT NULL,
                    T_001 INTEGER, {additional_fields})""".replace(
                " NOT NULL", ""
            )
        )  # pylint: disable=C0301
        conn.execute("DROP TABLE IF EXISTS PRECHECK_STRUCTURE_TOTAUX")
        conn.execute(
            "CREATE TABLE PRECHECK_STRUCTURE_TOTAUX ("
            "testname TEXT UNIQUE NOT NULL, testresult TEXT)"
        )


@timeit
def analyze_header(fecfile, line, codec):
    header_error, dict_errors, dict_errors_fr = True, {}, {}
    log_event(line, 0)
    header_line = CheckHeader(fecfile, line)
    header_data = header_line.check_values
    list_champs = header_line.fields_lower
    header_data["codec"] = codec

    if "map" not in header_data:
        if "delim_ok" in header_data and "delimiter" in header_data:
            if header_data["field_count"] < 18:
                dict_errors["header_errors"] = (
                    "Header has not enough 18 fields to continue."
                    "The field {} can not be detected".format(
                        ", ".join(header_data["missing"])
                    )
                )
                dict_errors_fr["header_errors"] = (
                    "L'entete n'a pas suffisament 18 champs mininum pour continuer. "
                    "Le champ {} n'est pas détecté".format(
                        ", ".join(header_data["missing"])
                    )
                )
                log_event(
                    "Header has not enough 18 champs to continue. Header has the missing principal champ {}".format(
                        ", ".join(header_data["missing"])
                    ),
                    jobid,
                )
                log_event("Header has not enough 18 champs to continue", jobid)
                query = None
            elif header_data["missing"]:
                # >= 18 fields
                if len(header_data["missing"]) > 1:
                    log_event(
                        f"The fields {', '.join(header_data['missing'])} are missing",
                        jobid,
                    )
                    dict_errors[
                        "header_errors"
                    ] = f"The fields {', '.join(header_data['missing'])} are missing"
                    dict_errors_fr[
                        "header_errors"
                    ] = f"Les champs {', '.join(header_data['missing'])} sont manquants"
                else:
                    log_event(
                        f"The field {header_data['missing'][0]} is missing",
                        jobid,
                    )
                    dict_errors[
                        "header_errors"
                    ] = f"The field {header_data['missing'][0]} is missing"
                    dict_errors_fr[
                        "header_errors"
                    ] = f"Le champ {header_data['missing'][0]} est manquant"
            else:
                header_error = False
        else:
            log_event("Header NOT good enough to continue", jobid)
            dict_errors["header_errors"] = "Header NOT good enough to continue"
            dict_errors_fr[
                "header_errors"
            ] = "L'entete n'est pas suffisant bien pour continuer"
    else:
        header_error = False
    return header_data, header_error, dict_errors, dict_errors_fr


def analyze_line(line, header_data, line_number, previous, digits, precheck):
    champs_error, champs_error_fr = None, None
    NL = LineImport(line, header_data)  # pylint: disable=C0103

    try:
        if int(NL.map["ValidDate"]) < previous:
            sorting = 1
        else:
            sorting = 0
        previous = int(NL.map["ValidDate"])
    except ValueError:
        sorting = 1

    params = (
        line_number,
        NL.map["JournalCode"],
        NL.map["JournalLib"],
        NL.map["EcritureNum"],
        NL.map["EcritureDate"],
        NL.map["CompteNum"],
        NL.map["CompteLib"],
        NL.map["CompAuxNum"],
        NL.map["CompAuxLib"],
        NL.map["PieceRef"],
        NL.map["PieceDate"],
        NL.map["EcritureLib"],
        NL.map["Debit"],
        NL.map["Credit"],
        NL.map["Montant"],
        NL.map["Sens"],
        NL.map["EcritureLet"],
        NL.map["DateLet"],
        NL.map["ValidDate"],
        NL.map["Montantdevise"],
        NL.map["Idevise"],
        NL.newdates["EcritureDate"],
        NL.newdates["PieceDate"],
        NL.newdates["DateLet"],
        NL.newdates["ValidDate"],
        NL.amounts["Debit"],
        NL.amounts["Credit"],
        NL.amounts["Montant"],
        NL.amounts["Montantdevise"],
        int(NL.info["encoding"]),
        int(NL.info["eol"]),
        int(NL.info["count"]),
        NL.info["length"],
        int(NL.info["emptyline"]),
        sorting,
    )

    # if not NL.info["encoding"]:
    #     precheck = False
    #     champs_error =
    if not NL.info["count"] and NL.info["encoding"]:
        precheck = False
        champs_error = "Line {0} has {1} fields in comparison with header {2} fields".format(
            line_number, len(NL.fields), NL.header["field_count"]
        )
        champs_error_fr = "Ligne {0} has {1} champs en comparisant avec l'entete {2} champs".format(
            line_number, len(NL.fields), NL.header["field_count"]
        )
    if NL.info["digits"] > digits:
        digits = NL.info["digits"]
    return params, champs_error, champs_error_fr, previous, digits, precheck


@timeit
def precheck_fec(fecfile: str, dbname: str, this_file_log: FileLog) -> bool:  # pylint: disable=R0915
    """Main function"""

    log_event("Starting with %s" % fecfile, jobid)

    previous, digits = 0, 0
    batch, list_champs_error, list_champs_error_fr = [], [], []

    initialize_db(dbname)

    with Connector(dbname) as conn:
        codec = find_encoding(fecfile)

        with open(fecfile, "rb") as file:
            precheck_data = []
            (
                header_data,
                header_error,
                dict_errors,
                dict_errors_fr,
            ) = analyze_header(fecfile, file.__next__(), codec)
            precheck = not header_error

            if not header_error:
                query = "INSERT INTO FEC (LineInFile, JournalCode, JournalLib, EcritureNum, EcritureDate, \
                         CompteNum, CompteLib, CompAuxNum, CompAuxLib, PieceRef, \
                         PieceDate, EcritureLib, Debit, Credit, Montant, Sens, \
                         EcritureLet, DateLet, ValidDate, Montantdevise, Idevise, \
                         C_EcritureDate, C_PieceDate, C_DateLet, C_ValidDate, \
                         C_Debit, C_Credit, C_Montant, C_Montantdevise, \
                         Encoding, Eol, FieldCount, LineLength, EmptyLine, T_001) \
                         VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"

                for line_number, line in enumerate(file, start=2):
                    # @TODO: Attention, on ne rentrera jamais dans le cas eol == '\r'
                    (
                        params,
                        champs_error,
                        champs_error_fr,
                        previous,
                        digits,
                        precheck,
                    ) = analyze_line(
                        line,
                        header_data,
                        line_number,
                        previous,
                        digits,
                        precheck,
                    )
                    batch.append(params)
                    if champs_error is not None:
                        list_champs_error.append(champs_error)
                        list_champs_error_fr.append(champs_error_fr)

                    if batch and line_number % 1000000 == 0:
                        print(line_number, "rows integrated")
                        conn.executemany(query, batch)
                        batch = []

                conn.executemany(query, batch)
                precheck_data.append(("nb_lignes_avec_entete", line_number))
                precheck_data.append(("digits", digits))

                log_event("%s line(s) read" % line_number, jobid)

        if list_champs_error:
            dict_errors["champs_errors"] = ". ".join(list_champs_error)
        if list_champs_error_fr:
            dict_errors_fr["champs_errors"] = ". ".join(list_champs_error_fr)

        if dict_errors:
            precheck_data += list(dict_errors.items())
        if dict_errors_fr:
            precheck_data += list(
                (v + "_fr", k) for v, k in dict_errors_fr.items()
            )
        fecfile_basename = os.path.basename(fecfile)
        filename_ok = is_filename_valid(fecfile_basename)
        precheck_data.append(("filename", fecfile_basename))
        precheck_data.append(("filename_ok", filename_ok))
        precheck_data.append(("Structure_Header_Error", header_error))

        conn.executemany(
            "INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname, testresult) VALUES (?, ?)",
            precheck_data,
        )

        if not header_error:
            # Launch 00_pre_check.sql
            launch_sql_file("00_pre_check.sql", "SQL", conn)

    store_header(header_data, dbname)

    if precheck:
        log_event("Precheck OK", jobid)
    else:
        log_event("Precheck KO!!!", jobid)

    return precheck


def store_header(info: Dict, dbname: str) -> None:
    """Store header results into DB"""

    with Connector(dbname) as conn:
        for par in info:

            if isinstance(info[par], list):
                testresult = ", ".join(info[par])
            elif par == "eol":
                testresult = info[par]
            elif isinstance(info[par], dict) or par in ("eol_regex",):
                continue
            else:
                testresult = info[par]

            conn.execute(
                "INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname, testresult) VALUES (?,?)",
                ("header_" + par, testresult),
                commit=False,
            )

        conn.commit()


@timeit
def post_process(dbname: str) -> bool:
    """If PRECHECK OK"""
    # RUNNING TESTS
    process_errors = run_sql_files(dbname)
    report = None
    if process_errors == []:
        log_event("All SQL files were processed correctly", jobid)
        # CREATING REPORT
        create_report = ConnectJSONtoReport(dbname)
        filetocheck = create_report.file2create
        if os.path.isfile(filetocheck):
            filesize = os.path.getsize(filetocheck)
            log_event(
                "Report '%s' created (%s bytes)" % (filetocheck, filesize),
                jobid,
            )
            res = True
            report = filetocheck
        else:
            log_event("Report NOT created!!!", jobid)
            res = False
        log_event(
            "Next available test number: T_%s" % create_report.available, jobid
        )

    else:
        for err in process_errors:
            log_event(err, jobid)
        log_event("Report NOT created!!!", jobid)
        res = False
    return res, report


# @timeit
def get_precheck(dbname: str) -> bool:
    """If PRECHECK KO"""
    create_report = PrecheckJSON(dbname)
    filetocheck = create_report.file2create
    if os.path.isfile(filetocheck):
        filesize = os.path.getsize(filetocheck)
        log_event(
            "Precheck report '%s' created (%s bytes)"
            % (filetocheck, filesize),
            jobid,
        )
        res = True
    else:
        log_event("Precheck report NOT created!!!", jobid)
        res = False
    return res, filetocheck


def insert_z_do_not_remove_tax_return(dbname):

    with Connector(dbname) as conn:
        with open(GConstants.TAX_RETURN_FILE, encoding="utf8") as fic:
            lines = list(csv.reader(fic, delimiter=",", quotechar='"'))
        conn.execute("DROP TABLE IF EXISTS Z_DO_NOT_REMOVE_TAX_RETURN")
        query = "CREATE TABLE Z_DO_NOT_REMOVE_TAX_RETURN ({})".format(
            ", ".join([f"{field} TEXT" for field in lines[0]])
        )
        conn.execute(query)
        query = "INSERT INTO Z_DO_NOT_REMOVE_TAX_RETURN VALUES ({})".format(
            ", ".join(["?"] * len(lines[0]))
        )
        conn.executemany(query, lines[1:])


def insert_z_do_not_remove_pcg(dbname):
    lines = []
    with Connector(dbname) as conn:
        with open(GConstants.PCG_FILE, "r", encoding="cp1252") as fic:
            for index, line in enumerate(fic):
                lines.append(line.replace("\n", "").split("|"))
        conn.execute("DROP TABLE IF EXISTS Z_DO_NOT_REMOVE_PCG")
        query = "CREATE TABLE Z_DO_NOT_REMOVE_PCG ({})".format(
            ", ".join([f"{field} TEXT" for field in lines[0]])
        )
        conn.execute(query)
        query = "INSERT INTO Z_DO_NOT_REMOVE_PCG VALUES ({})".format(
            ", ".join(["?"] * len(lines[0]))
        )
        conn.executemany(query, lines[1:])


# STATUS
# 0=NEW
# 1=PROCESS       
#-- AHORA STATUS 2 ES PROCESSING
# 5=2+3 Precheck positive / RDF report OK / Precheck report OK
# 4=1+3 Precheck positive / RDF report OK / Precheck report KO

# 3=2+1 Precheck positive / RDF report KO / Precheck report OK
# 2=1+1 Precheck positive / RDF report KO / Precheck report KO

# 7=2+5 Precheck négative / Pas de RDF / Precheck report OK
# 6=1+5 Precheck négative / Pas de RDF / Precheck report KO

# 8=EXCEPTION (TAXLAB.PY)


#@timeit
def new_process(fecfile: str, jid: int) -> int:
    """Launch a process and returns an error code"""
    db_name = os.path.join(
        os.path.dirname(fecfile),
        os.path.basename(fecfile).split(".")[0] + ".db",
    )
    this_file_log = FileLog(db_name)

    global jobid
    jobid = jid

    run_test = precheck_fec(fecfile, db_name, this_file_log)

    config_data = retrieve_queue(jobid)
    store_parameters(config_data, db_name)

    if run_test:  # PRECHECK PASSED
        insert_z_do_not_remove_tax_return(db_name)
        insert_z_do_not_remove_pcg(db_name)

        status, report_format = post_process(db_name)
        if status:
            CheckTaxReturn(fecfile, db_name)
            create_excel(db_name)
            res = 4  # RDF REPORT OK
        else:
            res = 2  # RDF REPORT KO
    else:  # PRECHECK NOT PASSED
        res = 6
        report_format = None

    # PRECHECK NOT PASSED
    status, report_precheck = get_precheck(db_name)
    if status:
        res += 2  # PRECHECK REPORT OK
    else:
        res += 1  # PRECHECK REPORT KO

    return res, report_precheck, report_format

def create_synthese(fecfile):
    db_name = os.path.join(
        os.path.dirname(fecfile),
        os.path.basename(fecfile).split(".")[0] + ".db",
    )
    with Connector(db_name) as conn:
        data = conn.execute('SELECT * FROM FEC')
        names = [description[0] for description in data.description]
        df_fec = pd.DataFrame(data, columns=names)

    df = pd.read_excel(
        GConstants().TEST_LIST_AND_NAMES_FILE_ORDER, engine="openpyxl", dtype='str'
    )
    df = df[['Référence du test', 'Nom du test', 'Rubrique']]
    df['Execution'] = df['Nombre_résultats'] = ''
    for i in range(len(df)):
        test_name = df['Référence du test'].iloc[i]
        try:
            value_test = df_fec[test_name].unique()
            df['Execution'].iloc[i] = 'Y'
        except KeyError:
            df['Execution'].iloc[i] = 'N'
            df['Nombre_résultats'].iloc[i] = 'N/A'
        if len(value_test) == 1:
            if df_fec[test_name].unique()[0] == 0:
                df['Nombre_résultats'].iloc[i] = value_test[0]
            else:
                df['Nombre_résultats'].iloc[i] = df_fec[df_fec[test_name] == 1].shape[0]
        else:
            df['Nombre_résultats'].iloc[i] = df_fec[df_fec[test_name] == 1].shape[0]
    df.to_excel("data/" + "Synthèse_" + os.path.basename(db_name).split(".")[0] + '.xlsx', index=False)


if __name__ == "__main__":
    import sys
    import time

    try:
        os.remove("log_time.csv")
    except FileNotFoundError:
        pass

    START = time.time()
    new_process(sys.argv[1], jobid + 1)
    ELAPSED = (time.time() - START) / 60.0
    print("%.0f min to process" % ELAPSED)
