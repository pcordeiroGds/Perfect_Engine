"""This module create a JSON from the SQLite DB"""

from engine.db_connect import Connector
import os
import datetime
from typing import List, Dict, Tuple
from docxtpl import DocxTemplate, RichText  # type: ignore
import pandas as pd
from engine.global_constants import GConstants
from engine.log import log_event


def test_filter(data: List) -> List[str]:
    """Filtre les noms de colonne avec un T. 2 tests."""
    res = list(zip(*list(data)))
    return list(filter(lambda x: x.startswith("T_"), res[1]))


def create_report(json_data: Dict, template: str, file_save: str) -> None:
    """Creates the report"""
    tpl = DocxTemplate(template)
    tpl.render(json_data)
    tpl.save(file_save)


def format_date(datestr: str) -> str:
    """Formater les dates pour affichage"""
    if isinstance(datestr, str):
        if len(datestr) == 8:
            return datestr[6:8] + "/" + datestr[4:6] + "/" + datestr[0:4]
        elif len(datestr) == 10:
            return datestr[8:10] + "/" + datestr[5:7] + "/" + datestr[0:4]
        else:
            return datestr
    else:
        return datestr

def cust_form(strnumber: str) -> str:
    """Format numbers to string"""
    # Format the number
    number = format(float(strnumber), ",.2f").replace(",", " ").replace(".", ",")

    # Check for negative zero and convert to zero if necessary
    if number == '-0,00':
        number = '0,00'
    return number


def check_requis(data: str) -> bool:
    """alimenation du test est requise ou a blanc si non utilisé"""
    # A relire
    return bool(
        data
        in [
            "T_052",
            "T_054",
            "T_053",
            "JOURNAL_WITHOUT_COMPAUXNUM_COMPAUXLIB",
            "JOURNAL_WITHOUT_ECRITURELET_DATELET",
            "JOURNAL_WITHOUT_MONTANTDEVISE_IDEVISE",
        ]
    )


def yes_no2(test: str, langue) -> RichText:
    """Yes/No"""
    rich = RichText()
    if langue == "en":
        if int(test) == 0:
            rich.add("Yes", color="006100", bold=True)
        else:
            rich.add("?", color="9C0006", bold=True)
    else:
        if int(test) == 0:
            rich.add("Oui", color="006100", bold=True)
        else:
            rich.add("?", color="9C0006", bold=True)
    return rich


def anomalie2(test: str) -> RichText:
    """Retourne le nombre d'erreur formaté"""
    rich = RichText()
    if int(test) == 0:
        rich.add("-")
    else:
        rich.add(format(int(test), ",").replace(",", " "))
    return rich


def check_yn2(test: str) -> str:
    """Retourne un code couleur"""
    if int(test) == 0:
        color = "C6EFCE"
    else:
        color = "FFFFFF"
    return color


class ConnectJSONtoReport:
    """Class to connect the DB and the report"""

    font = "EYInterstate Light"

    def __init__(self, db_name: str):

        self.db_name = db_name
        self.t_tests, self.t_colors = self.get_results()
        self.h_tests = self.get_tests()
        self.tables = self.get_tables()
        self.available = self.last_avail()
        self.pieceRefSummary = self.get_pieceRef_summary()
        self.pieceRefSummaryTotals = self.get_pieceRef_summary_totals()
        self.pieceDateSummaryTable = self.get_pieceDate_summary()
        self.pieceDateSummaryTotals = self.get_pieceDate_summary_totals()
        self.nonCompliantTab = self.get_nonCompliant_tab()
        self.totalsTab = self.get_totals_tab()
        self.totalsJournalCodeTab = self.get_totals_journal_code_tab()
        self.totalsEcritureNumTab = self.get_totals_ecritureNum_tab()
        self.EcritureDateSummary = self.get_Ecriture_Date_Summary_tab()
        self.PieceDateSummary = self.get_Piece_Date_Summary_tab()
        self.DateLetSummary = self.get_Date_Let_Summary_tab()
        self.ValidDateSummary = self.get_Valid_Date_Summary_tab()
        self.JournalCodeLibAnomalies = self.get_Journal_code_lib_anomalies_summary()
        self.CompteNumLibAnomalies = self.get_Compte_num_lib_anomalies_summary()
        self.CompAuxNumLibAnomalies = self.get_CompAux_num_lib_anomalies_summary()
        self.JournalCodeEcritureNumAnomalies = self.get_JournalCode_EcritureNum_anomalies_summary()
        self.JCodeENumEcritureDateAnomalies = self.get_JCode_ENum_EcritureDate_anomalies_summary()
        self.JCodeENumPieceRefAnomalies = self.get_JCode_ENum_PieceRef_anomalies_summary()
        self.JCodeENumPieceDateAnomalies = self.get_JCode_ENum_PieceDate_anomalies_summary()
        self.JCodeENumValidDateAnomalies = self.get_JCode_ENum_ValidDate_anomalies_summary()
        

        jinja_data = self.create_json()
        template2use = self.det_template()
        self.file2create = self.det_reportname()

        create_report(jinja_data, template2use, self.file2create)

    def get_tests(self) -> Dict[str, str]:
        """Obtient les résultats de la table PRECHECK_STRUCTURE_TOTAUX"""
        with Connector(self.db_name) as conn:
            alltests = conn.execute(
                "SELECT testname,testresult FROM PRECHECK_STRUCTURE_TOTAUX"
            ).fetchall()
        testdict = {}
        for row in alltests:
            testdict[row[0]] = row[1]
        return testdict

    def get_results(self) -> Tuple[Dict[str, int], Dict[str, str]]:
        """Obtient les résultats des tests T"""
        with Connector(self.db_name) as conn:
            testnames = test_filter(conn.get_table_info("FEC"))

            sql = "SELECT "
            for test in testnames:
                sql += "SUM(%s)," % test
            sql = sql[:-1] + " FROM FEC"

            testresults = conn.execute(sql).fetchone()

        testdict = {}
        colors = {}
        for counter, value in enumerate(testnames):
            testdict[value] = testresults[counter]

            if testresults[counter] == 0:
                colors[value] = "C6EFCE"
            else:
                colors[value] = "FFCCCC"

        return testdict, colors

    def get_tables(self) -> Dict[str, str]:
        """Retourne la liste des tables avec le compte"""
        with Connector(self.db_name) as conn:
            return {
                table[0]: str(
                    conn.execute(
                        "SELECT COUNT(*) FROM %s" % table[0]
                    ).fetchone()[0]
                )
                for table in conn.get_tables()
            }

    def get_balance(self):
        with Connector(self.db_name) as conn:
            balance = conn.execute(
                "SELECT SUM(C_Debit)-SUM(C_Credit) FROM FEC"
            ).fetchall()[0][0]
            return str("%.2f" % balance).replace(".", ",")

    def get_balance_entries(self):
        with Connector(self.db_name) as conn:
            balance = conn.execute(
                "SELECT SUM(V_DEBIT)-SUM(V_CREDIT) FROM unbalance_journal_entries"
            ).fetchall()[0][0]
            if balance:
                return str("%.2f" % balance).replace(".", ",")
            else:
                return "0,00"

    def get_balance_journal(self):
        with Connector(self.db_name) as conn:
            balance = conn.execute(
                "SELECT SUM(V_DEBIT)-SUM(V_CREDIT) FROM unbalanced_journal"
            ).fetchall()[0][0]
            if balance:
                return str("%.2f" % balance).replace(".", ",")
            else:
                return "0,00"

    def fichier_t_test(self, test: str) -> str:
        """Retourne le fichier d'erreur le cas s'il existe"""
        rich = ""
        df = pd.read_excel(
            GConstants().TEST_LIST_AND_NAMES_FILE, engine="openpyxl"
        )
        dict_test = df.set_index("Référence du test").T.to_dict("list")
        bookname = ""
        for key, value in dict_test.items():
            if test == key:
                bookname = (
                    os.path.basename(self.db_name).split(".")[0]
                    + "_"
                    + value[0]
                    + ".xls\n"
                )
        # bookname = os.path.basename(self.db_name).split('.')[0] + '_'+test+'.xls\n'
        if self.t_tests[test] > 0 and bookname != "":
            rich += bookname
        return rich

    def fichier_table(self, table: str) -> str:
        """Retourne le fichier d'erreur le cas s'il existe"""
        rich = ""
        bookname = (
            os.path.basename(self.db_name).split(".")[0]
            + "_"
            + table
            + ".xls\n"
        )
        if int(self.tables[table]) > 0:
            rich += bookname
        return rich

    def files_list(self) -> Dict[str, RichText]:
        """Concatène les erreurs contenues en colonnes T mais aussi en tables"""
        files = {}
        for file in self.tables:
            files[file] = RichText(self.fichier_table(file))
        for file in self.t_tests:
            files[file] = RichText(self.fichier_t_test(file))
        return files

    def last_avail(self) -> int:
        """Get the next available test number"""
        return max([int(test.replace("T_", "")) for test in self.t_tests]) + 1

    def shortd(self, test: int) -> int:
        """Shortcut for getting test result. 2 tests."""
        if test > 99:
            full = self.t_tests["T_" + str(test)]
        else:
            full = self.t_tests["T_0" + str(test)]
        return full

    def yes_no(self, field: str, langue) -> RichText:
        """Yes/No"""
        rich = RichText()
        if langue == "en":
            if self.t_tests[field] == 0:
                rich.add("Yes", color="006100", bold=True)
            else:
                rich.add("No", color="9C0006", bold=True)
        else:
            if self.t_tests[field] == 0:
                rich.add("Oui", color="006100", bold=True)
            else:
                rich.add("Non", color="9C0006", bold=True)
        return rich

    def check_yn(self, field: str) -> str:
        """Retourne un code couleur"""
        if self.t_tests[field] == 0:
            color = "C6EFCE"
        else:
            color = "FFCCCC"
        return color

    def anomalie(self, field: str) -> RichText:
        """Retourne le nombre d'erreur formaté"""
        rich = RichText()
        if self.t_tests[field] == 0:
            rich.add("-")
        else:
            rich.add(format(self.t_tests[field], ",").replace(",", " "))
        return rich

    def check_alim(self, test: str, field: str, langue) -> Dict:
        """Verifie alimentation de champ"""
        return {
            "nchamp": RichText(field, font=self.font),
            "tchamp": self.yes_no(test, langue),
            "ali": check_requis(test),
            "id": self.anomalie(test),
            "bg": self.check_yn(test),
        }

    def check_deci(self, test: str, field: str, langue) -> Dict:
        """Verifie nombres"""
        return {
            "nchamp": RichText(field, font=self.font),
            "tchamp": self.yes_no(test, langue),
            "id": self.anomalie(test),
            "bg": self.check_yn(test),
        }

    def yn_multi(self, data: List[int], langue) -> Tuple[RichText, str]:
        """Verifie plusieurs tests à la fois"""
        rich = RichText()
        if langue == "fr":
            res = "Oui"
        else:
            res = "Yes"

        for sometest in data:
            if self.shortd(sometest) > 0:
                if langue == "fr":
                    res = "Non"
                else:
                    res = "No"
                break
        if res == "Yes":
            rich.add("Yes", color="006100", bold=True)
            backgnd = "C6EFCE"
        elif res == "Oui":
            rich.add("Oui", color="006100", bold=True)
            backgnd = "C6EFCE"
        else:
            if res == "Non":
                rich.add("Non", color="9C0006", bold=True)
                backgnd = "FFCCCC"
            else:
                rich.add("No", color="9C0006", bold=True)
                backgnd = "FFCCCC"
        return rich, backgnd

    def check_date(self, field: str, tests: List[int], langue) -> Dict:
        """Fonction spécifique pour les dates"""
        return {
            "nchamp": RichText(field, font=self.font),
            "multi": self.yn_multi(tests, langue)[0],
            "bg": self.yn_multi(tests, langue)[1],
            "fline": self.shortd(tests[0]),
            "yline": self.shortd(tests[1]),
            "mline": self.shortd(tests[2]),
            "dline": self.shortd(tests[3]),
            "eline": self.shortd(tests[4]),
        }

    def det_template(self) -> str:
        """Get the template to use"""
        if self.h_tests["cfg_langue"].lower().startswith("fr"):
            template2use = "templates/DO_NOT_REMOVE_TEMPLATE_FR.docx"
        else:
            template2use = "templates/DO_NOT_REMOVE_TEMPLATE_EN.docx"
        return template2use

    def det_reportname(self) -> str:
        """Generates the report name"""
        if self.h_tests["cfg_langue"].lower().startswith("fr"):
            middle = "_Revue_format_FEC_"
        else:
            middle = "_AEF_format_review_"
        workdir = os.path.dirname(self.db_name)
        return os.path.join(
            workdir,
            datetime.datetime.today().strftime("%Y%m%d_")
            + self.h_tests["cfg_nom_societe"]
            + middle
            + self.h_tests["cfg_date_cloture"]
            + ".docx",
        )

    def get_firstalim(self) -> List[int]:
        """Liste des champs obligatoire"""
        alim_oblig = [58, 59, 60, 61, 62, 63, 64, 65, 66, 71, 52, 54, 53]
        if int(self.h_tests["header_dc"]) == 1:
            alim_oblig.append(44)
            alim_oblig.append(45)
        else:
            alim_oblig.append(69)
            alim_oblig.append(70)
        return alim_oblig

    def display_alimentations(self) -> Tuple[bool, int]:
        """Check si un des tests en echec"""
        alim_oblig = self.get_firstalim()
        errors = 0
        for test in alim_oblig:
            if self.shortd(test) != 0:
                errors += 1
        if errors != 0:
            res = (True, errors)
        else:
            res = (False, errors)
        return res

    def erreurs_list(self, errlist: List[int]) -> RichText:
        """Fichiers d'erreurs pour les champs obligatoires"""
        err_alim = RichText(font=self.font)
        for test in errlist:
            if test > 99:
                err_alim.add(self.fichier_t_test("T_" + str(test)))
            else:
                err_alim.add(self.fichier_t_test("T_0" + str(test)))
        return err_alim

    def display_alimentations2(self) -> Tuple[bool, int]:
        """Check si un des tests en echec"""
        errors = 0
        if int(self.tables["JOURNAL_WITHOUT_COMPAUXNUM_COMPAUXLIB"]) > 0:
            errors += 1
        if int(self.tables["JOURNAL_WITHOUT_ECRITURELET_DATELET"]) > 0:
            errors += 1
        if int(self.tables["JOURNAL_WITHOUT_MONTANTDEVISE_IDEVISE"]) > 0:
            errors += 1

        if errors != 0:
            res = (True, errors)
        else:
            res = (False, errors)
        return res

    def n_decimale(self) -> Tuple[bool, int]:
        """Check si un des tests en echec"""
        errors = 0
        if self.t_tests["T_096"] > 0 and int(self.h_tests["header_dc"]) == 1:
            errors += 1
        if self.t_tests["T_097"] > 0 and int(self.h_tests["header_dc"]) == 1:
            errors += 1
        if self.t_tests["T_098"] > 0 and int(self.h_tests["header_dc"]) == 0:
            errors += 1
        if self.t_tests["T_099"] > 0:
            errors += 1

        if errors != 0:
            res = (True, errors)
        else:
            res = (False, errors)
        return res

    def get_pieceRef_summary(self):
        conn = Connector(self.db_name)
        cur2 = conn.execute(
            "SELECT * FROM %s LIMIT %s"
            % ("PIECE_REF_ESCRITURENUM_SUMMARY", GConstants.MAX_ERROR_LINES)
        )
        return cur2.fetchall()

    def get_pieceRef_summary_totals(self):
        conn = Connector(self.db_name)
        cur2 = conn.execute(
            "SELECT * FROM %s LIMIT %s"
            % ("PIECE_REF_ESCRITURENUM_SUMMARY_TOTALS", GConstants.MAX_ERROR_LINES)
        )
        return cur2.fetchone()

    def get_pieceDate_summary(self):
        conn = Connector(self.db_name)
        cur2 = conn.execute(
            "SELECT * FROM %s LIMIT %s"
            % ("PIECE_DATE_ESCRITURENUM_SUMMARY", GConstants.MAX_ERROR_LINES)
        )
        return cur2.fetchall()

    def get_pieceDate_summary_totals(self):
        conn = Connector(self.db_name)
        cur2 = conn.execute(
            "SELECT * FROM %s LIMIT %s"
            % ("PIECE_DATE_ESCRITURENUM_SUMMARY_TOTALS", GConstants.MAX_ERROR_LINES)
        )
        return cur2.fetchone()

    def get_nonCompliant_tab(self):
        conn = Connector(self.db_name)
        cur2 = conn.execute(
            "SELECT * FROM %s LIMIT %s"
            % ("LIST_NONCOMPLIANT_ACCOUNTS", GConstants.MAX_ERROR_LINES)
        )
        return cur2.fetchall()

    def get_totals_tab(self):
        conn = Connector(self.db_name)
        cur2 = conn.execute(
            "SELECT * FROM %s LIMIT %s"
            % ("SUMS_VALUES", GConstants.MAX_ERROR_LINES)
        )
        return cur2.fetchall()

    def get_totals_journal_code_tab(self):
        conn = Connector(self.db_name)
        cur2 = conn.execute(
            "SELECT * FROM %s WHERE Total_Solde != 0 or Total_Montantdevise != 0 LIMIT %s"
            % ("SUMS_VALUES_JOURNAL_CODE", GConstants.MAX_ERROR_LINES)
        )
        return cur2.fetchall()

    def get_totals_ecritureNum_tab(self):
        conn = Connector(self.db_name)
        cur2 = conn.execute(
            "SELECT * FROM %s WHERE Total_Solde != 0 or Total_Montantdevise != 0 LIMIT %s"
            % ("SUMS_VALUES_ECRITURENUM", GConstants.MAX_ERROR_LINES)
        )
        res = cur2.fetchall()
        res = [
            {
                "JournalCode": row[0],
                "EcritureNum": row[1],
                "Total_Debit": cust_form(row[2]),
                "Total_Credit": cust_form(row[3]),
                "Total_Solde": cust_form(row[4]),
                "Total_Montantdevise": cust_form(row[5])
            }
            for row in res
            if (cust_form(row[4]) != '0,00' or cust_form(row[5]) != '0,00')
        ]
        return res[:10]

    #gpt
    def get_Ecriture_Date_Summary_tab(self): 
        conn = Connector(self.db_name)
        opening_date = self.h_tests["cfg_date_ouverture"][0:4] + "-" + self.h_tests["cfg_date_ouverture"][4:6] + "-" + self.h_tests["cfg_date_ouverture"][6:8]
        closing_date = self.h_tests["cfg_date_cloture"][0:4] + "-" + self.h_tests["cfg_date_cloture"][4:6] + "-" + self.h_tests["cfg_date_cloture"][6:8]

        cur2 = conn.execute(
            "SELECT MIN(EcritureDate), MAX(EcritureDate) FROM CONVERTED_ECRITUREDATE_AS_DATE"
        )
        borderDates = cur2.fetchone()
        
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM CONVERTED_ECRITUREDATE_AS_DATE WHERE EcritureDate < ?",
            (opening_date,)
        )
        beforeDates = cur2.fetchone()
        if beforeDates is None:
            beforeDates = (0,)
        
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM CONVERTED_ECRITUREDATE_AS_DATE WHERE EcritureDate > ?",
            (closing_date,)
        )
        afterDates = cur2.fetchone()
        if afterDates is None:
            afterDates = (0,)
        
        res = {
            "Min_Date": format_date(borderDates[0]), 
            "Max_Date": format_date(borderDates[1]),
            "Before_Dates": beforeDates[0], 
            "After_Dates": afterDates[0]
        }
        return res
    """def get_Ecriture_Date_Summary_tab(self): 
        conn = Connector(self.db_name)
        opening_date = self.h_tests["cfg_date_ouverture"][0:4] + "-" + self.h_tests["cfg_date_ouverture"][4:6] + "-" + self.h_tests["cfg_date_ouverture"][6:8]
        closing_date = self.h_tests["cfg_date_cloture"][0:4] + "-" + self.h_tests["cfg_date_cloture"][4:6] + "-" + self.h_tests["cfg_date_cloture"][6:8]

        cur2 = conn.execute(
            "SELECT MIN(EcritureDate), MAX(EcritureDate) FROM CONVERTED_ECRITUREDATE_AS_DATE"
        )
        borderDates = cur2.fetchone()
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM CONVERTED_ECRITUREDATE_AS_DATE WHERE EcritureDate < DATE(%s)"
            % (opening_date)
        )

        beforeDates = cur2.fetchone()
        if beforeDates is None:
            beforeDates = (0,)
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM CONVERTED_ECRITUREDATE_AS_DATE WHERE EcritureDate > DATE(%s)"
            % (closing_date)
        )
        afterDates = cur2.fetchone()
        if afterDates is None:
            afterDates = (0,)
        res = {"Min_Date" : format_date(borderDates[0]), "Max_Date": format_date(borderDates[1]),
                "Before_Dates" : beforeDates[0], "After_Dates": afterDates[0]}
        return res"""

    #gpt
    def get_Piece_Date_Summary_tab(self): 
        conn = Connector(self.db_name)
        
        # Convertir fechas de YYYYMMDD a YYYY-MM-DD
        opening_date = self.h_tests["cfg_date_ouverture"][0:4] + "-" + self.h_tests["cfg_date_ouverture"][4:6] + "-" + self.h_tests["cfg_date_ouverture"][6:8]
        closing_date = self.h_tests["cfg_date_cloture"][0:4] + "-" + self.h_tests["cfg_date_cloture"][4:6] + "-" + self.h_tests["cfg_date_cloture"][6:8]
        
        log_event(opening_date, 0)
        log_event(closing_date, 0)

        cur2 = conn.execute(
            "SELECT MIN(PieceDate), MAX(PieceDate) FROM CONVERTED_PIECEDATE_AS_DATE"
        )
        borderDates = cur2.fetchone()
        
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM CONVERTED_PIECEDATE_AS_DATE WHERE PieceDate < ?",
            (opening_date,)
        )
        beforeDates = cur2.fetchone()
        
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM CONVERTED_PIECEDATE_AS_DATE WHERE PieceDate > ?",
            (closing_date,)
        )
        afterDates = cur2.fetchone()
        
        res = {
            "Min_Date": format_date(borderDates[0]), 
            "Max_Date": format_date(borderDates[1]),
            "Before_Dates": beforeDates[0], 
            "After_Dates": afterDates[0]
        }

        # Debugging original
        cur2 = conn.execute(
            "SELECT PieceDate, PieceDate < ? FROM CONVERTED_PIECEDATE_AS_DATE",
            (opening_date,)
        )
        Dates = cur2.fetchall()
        log_event(Dates, 0)

        cur2 = conn.execute(
            "SELECT * FROM CONVERTED_PIECEDATE_AS_DATE WHERE PieceDate < ?",
            (opening_date,)
        )
        Dates = cur2.fetchall()
        log_event("SELECT * FROM CONVERTED_PIECEDATE_AS_DATE WHERE PieceDate < ?", 0)
        log_event(Dates, 0)

        return res



    """
    def get_Piece_Date_Summary_tab(self): 
        conn = Connector(self.db_name)
        opening_date = self.h_tests["cfg_date_ouverture"][0:4] + "-" + self.h_tests["cfg_date_ouverture"][4:6] + "-" + self.h_tests["cfg_date_ouverture"][6:8]
        closing_date = self.h_tests["cfg_date_cloture"][0:4] + "-" + self.h_tests["cfg_date_cloture"][4:6] + "-" + self.h_tests["cfg_date_cloture"][6:8]
        log_event(opening_date,0)
        log_event(closing_date,0)

        cur2 = conn.execute(
            "SELECT MIN(PieceDate), MAX(PieceDate) FROM CONVERTED_PIECEDATE_AS_DATE"
        )
        borderDates = cur2.fetchone()
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM CONVERTED_PIECEDATE_AS_DATE WHERE PieceDate < DATE(%s)"
            % (opening_date)
        )
        beforeDates = cur2.fetchone()
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM CONVERTED_PIECEDATE_AS_DATE WHERE PieceDate > DATE(%s)"
            % (closing_date)
        )
        afterDates = cur2.fetchone()
        res = {"Min_Date" : format_date(borderDates[0]), "Max_Date": format_date(borderDates[1]),
                "Before_Dates" : beforeDates[0], "After_Dates": afterDates[0]}

        #Debugging:
        cur2 = conn.execute(
            "SELECT PieceDate, PieceDate < DATE(%s) FROM CONVERTED_PIECEDATE_AS_DATE" % (opening_date)
        )
        Dates = cur2.fetchall()
        log_event(Dates, 0)

        cur2 = conn.execute(
            "SELECT * FROM CONVERTED_PIECEDATE_AS_DATE WHERE PieceDate < DATE(%s)" % (opening_date)
        )
        Dates = cur2.fetchall()
        log_event("SELECT * FROM CONVERTED_PIECEDATE_AS_DATE WHERE PieceDate < DATE(%s)" % (opening_date), 0)
        log_event(Dates, 0)
        ## Fin debugging

        return res
        """

    #gpt
    def get_Date_Let_Summary_tab(self): 
        conn = Connector(self.db_name)
        opening_date = self.h_tests["cfg_date_ouverture"][0:4] + "-" + self.h_tests["cfg_date_ouverture"][4:6] + "-" + self.h_tests["cfg_date_ouverture"][6:8]
        closing_date = self.h_tests["cfg_date_cloture"][0:4] + "-" + self.h_tests["cfg_date_cloture"][4:6] + "-" + self.h_tests["cfg_date_cloture"][6:8]

        cur2 = conn.execute(
            "SELECT MIN(DateLet), MAX(DateLet) FROM CONVERTED_DATELET_AS_DATE"
        )
        borderDates = cur2.fetchone()
        
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM CONVERTED_DATELET_AS_DATE WHERE DateLet < ?",
            (opening_date,)
        )
        beforeDates = cur2.fetchone()
        
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM CONVERTED_DATELET_AS_DATE WHERE DateLet > ?",
            (closing_date,)
        )
        afterDates = cur2.fetchone()
        
        res = {
            "Min_Date": format_date(borderDates[0]), 
            "Max_Date": format_date(borderDates[1]),
            "Before_Dates": beforeDates[0], 
            "After_Dates": afterDates[0]
        }
        return res

    """def get_Date_Let_Summary_tab(self): 
        conn = Connector(self.db_name)
        opening_date = self.h_tests["cfg_date_ouverture"][0:4] + "-" + self.h_tests["cfg_date_ouverture"][4:6] + "-" + self.h_tests["cfg_date_ouverture"][6:8]
        closing_date = self.h_tests["cfg_date_cloture"][0:4] + "-" + self.h_tests["cfg_date_cloture"][4:6] + "-" + self.h_tests["cfg_date_cloture"][6:8]

        cur2 = conn.execute(
            "SELECT MIN(DateLet), MAX(DateLet) FROM CONVERTED_DATELET_AS_DATE"
        )
        borderDates = cur2.fetchone()
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM CONVERTED_DATELET_AS_DATE WHERE DateLet < DATE(%s)"
            % (opening_date)
        )
        beforeDates = cur2.fetchone()
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM CONVERTED_DATELET_AS_DATE WHERE DateLet > DATE(%s)"
            % (closing_date)
        )
        afterDates = cur2.fetchone()
        res = {"Min_Date" : format_date(borderDates[0]), "Max_Date": format_date(borderDates[1]),
                "Before_Dates" : beforeDates[0], "After_Dates": afterDates[0]}
        return res"""
    #gpt
    def get_Valid_Date_Summary_tab(self): 
        conn = Connector(self.db_name)
        opening_date = self.h_tests["cfg_date_ouverture"][0:4] + "-" + self.h_tests["cfg_date_ouverture"][4:6] + "-" + self.h_tests["cfg_date_ouverture"][6:8]
        closing_date = self.h_tests["cfg_date_cloture"][0:4] + "-" + self.h_tests["cfg_date_cloture"][4:6] + "-" + self.h_tests["cfg_date_cloture"][6:8]

        cur2 = conn.execute(
            "SELECT MIN(ValidDate), MAX(ValidDate) FROM CONVERTED_VALIDDATE_AS_DATE"
        )
        borderDates = cur2.fetchone()
        
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM CONVERTED_VALIDDATE_AS_DATE WHERE ValidDate < ?",
            (opening_date,)
        )
        beforeDates = cur2.fetchone()
        
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM CONVERTED_VALIDDATE_AS_DATE WHERE ValidDate > ?",
            (closing_date,)
        )
        afterDates = cur2.fetchone()
        
        res = {
            "Min_Date": format_date(borderDates[0]), 
            "Max_Date": format_date(borderDates[1]),
            "Before_Dates": beforeDates[0], 
            "After_Dates": afterDates[0]
        }
        return res
    """def get_Valid_Date_Summary_tab(self): 
        conn = Connector(self.db_name)
        opening_date = self.h_tests["cfg_date_ouverture"][0:4] + "-" + self.h_tests["cfg_date_ouverture"][4:6] + "-" + self.h_tests["cfg_date_ouverture"][6:8]
        closing_date = self.h_tests["cfg_date_cloture"][0:4] + "-" + self.h_tests["cfg_date_cloture"][4:6] + "-" + self.h_tests["cfg_date_cloture"][6:8]

        cur2 = conn.execute(
            "SELECT MIN(ValidDate), MAX(ValidDate) FROM CONVERTED_VALIDDATE_AS_DATE"
        )
        borderDates = cur2.fetchone()
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM CONVERTED_VALIDDATE_AS_DATE WHERE ValidDate < DATE(%s)"
            % (opening_date)
        )
        beforeDates = cur2.fetchone()
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM CONVERTED_VALIDDATE_AS_DATE WHERE ValidDate > DATE(%s)"
            % (closing_date)
        )
        afterDates = cur2.fetchone()
        res = {"Min_Date" : format_date(borderDates[0]), "Max_Date": format_date(borderDates[1]),
                "Before_Dates" : beforeDates[0], "After_Dates": afterDates[0]}
        return res"""

    def get_Journal_code_lib_anomalies_summary(self):
        conn = Connector(self.db_name)
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM JOURNALCODE_JOURNALLIB_ASOCIATION WHERE distinctsJournalLib > 1"
        )
        return cur2.fetchone()[0]

    def get_Compte_num_lib_anomalies_summary(self):
        conn = Connector(self.db_name)
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM COMPTENUM_COMPTELIB_ASOCIATION WHERE distinctsCompteLib > 1"
        )
        return cur2.fetchone()[0]

    def get_CompAux_num_lib_anomalies_summary(self):
        conn = Connector(self.db_name)
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM COMPAUXNUM_COMPAUXLIB_ASOCIATION WHERE distinctsCompAuxLib > 1"
        )
        return cur2.fetchone()[0]

    def get_JournalCode_EcritureNum_anomalies_summary(self):
        conn = Connector(self.db_name)
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM JOURNALCODE_ECRITURENUM_ASOCIATION WHERE distinctsJournalCode > 1"
        )
        return cur2.fetchone()[0]
    
    def get_JCode_ENum_EcritureDate_anomalies_summary(self):
        conn = Connector(self.db_name)
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM JCODE_ENUM_ECRITUREDATE_ASOCIATION WHERE distinctsEcritureDate > 1"
        )
        return cur2.fetchone()[0]
    
    def get_JCode_ENum_PieceRef_anomalies_summary(self):
        conn = Connector(self.db_name)
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM JCODE_ENUM_PIECEREF_ASOCIATION WHERE distinctsPieceRef > 1"
        )
        return cur2.fetchone()[0]

    def get_JCode_ENum_PieceDate_anomalies_summary(self):
        conn = Connector(self.db_name)
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM JCODE_ENUM_PIECEDATE_ASOCIATION WHERE distinctsPieceDate > 1"
        )
        return cur2.fetchone()[0]

    def get_JCode_ENum_ValidDate_anomalies_summary(self):
        conn = Connector(self.db_name)
        cur2 = conn.execute(
            "SELECT COUNT(*) FROM JCODE_ENUM_VALIDDATE_ASOCIATION WHERE distinctsValidDate > 1"
        )
        return cur2.fetchone()[0]

    def create_json(self) -> Dict:
        """Produit le JSON utilisé par Jinja"""
        if self.h_tests["SumClasse7"] != "0.0":
            sumclasse7 = cust_form(str(-float(self.h_tests["SumClasse7"])))
        else:
            sumclasse7 = cust_form(str(float(self.h_tests["SumClasse7"])))

        jinja_data = {
            "tests": self.t_tests,
            "colors": self.t_colors,
            "infos": self.h_tests,
            "tables": self.tables,
            "errors": self.files_list(),
            "n_societe": self.h_tests["cfg_nom_societe"],
            "n_societe1": RichText(
                self.h_tests["cfg_nom_societe"],
                font=self.font,
                size="32",
                bold=True,
            ),
            "nom_date": datetime.datetime.today().strftime("%d/%m/%Y"),
            "date_ouverture": format_date(self.h_tests["cfg_date_ouverture"]),
            "date_cloture": format_date(self.h_tests["cfg_date_cloture"]),
            "report_nouveau": self.h_tests["cfg_report_nouveau"],
            "langue": self.h_tests["cfg_langue"],
            "n_fichier": self.h_tests["filename"],
            "file_balance": self.get_balance(),
            "balance_entries": self.get_balance_entries(),
            "balance_journal": self.get_balance_journal(),
            "CONSISTENCY_DEFAULT_PIECEDATE": self.t_tests["T_047"],
            "CONSISTENCY_DEFAULT_PIECEREF": self.t_tests["T_046"],
            "UNBALANCE_JOURNAL_ENTRIES": self.tables[
                "UNBALANCE_JOURNAL_ENTRIES"
            ],
            "UNBALANCED_JOURNAL": self.tables["UNBALANCED_JOURNAL"],
            "UNBALANCED_GENERAL_LEDGER": self.tables[
                "UNBALANCED_GENERAL_LEDGER"
            ],
            "S1_07_08": self.t_tests["T_050"],
            "S1_07_10": self.t_tests["T_092"],
            "S1_07_11": self.t_tests["T_048"],
            "S1_07_12": self.t_tests["T_049"],
            "classe_6": cust_form(self.h_tests["SumClasse6"]),
            "classe_7": sumclasse7,
            "compta_paragraph": bool(self.t_tests["T_039"]),
            "conv_paragraph": bool(self.t_tests["T_094"]),
            "d_paragraph1": bool(self.t_tests["T_095"]),
            "deci_paragraph": self.n_decimale()[0],
            "devise1": self.erreurs_list(
                [51]
            ),  #'devise1':file_errors_RC(['S1_07_09']),
            "devise2": self.erreurs_list(
                [49]
            ),  #'devise2':file_errors_RC(['S1_07_12']),
            "devise3": self.erreurs_list(
                [50]
            ),  #'devise3':file_errors_RC(['S1_07_08']),
            "devise4": self.erreurs_list(
                [48]
            ),  #'devise4':file_errors_RC(['S1_07_11']),
            "devise5": self.erreurs_list(
                [92]
            ),  #'devise5':file_errors_RC(['S1_07_10']),
            "devise6": self.erreurs_list(
                [93]
            ),  #'devise6':file_errors_RC(['S1_07_13']),
            "emptypiecedate": not (bool(self.h_tests["cfg_piecedate"])),
            "emptypieceref": not (bool(self.h_tests["cfg_pieceref"])),
            "fichier1": self.erreurs_list(
                self.get_firstalim()
            ),  #'fichier1': file_errors_RC(alim_oblig),
            "fichier10": self.erreurs_list(
                [46, 47]
            ),  #'fichier10':file_errors_RC(['S1_08_02','S1_08_03']), #OK
            "fichier11": self.erreurs_list(
                [100, 44, 101]
            ),  #'fichier11':file_errors_RC(['S1_07_07','S1_01_11']), #OK
            "fichier12": self.erreurs_list(
                [57]
            ),  #'fichier12':file_errors_RC(['S1_07_04']),            #OK
            #'fichier2': file_errors_RC(alim_fac),
            "fichier2": RichText(
                self.fichier_table("JOURNAL_WITHOUT_COMPAUXNUM_COMPAUXLIB")
                + self.fichier_table("JOURNAL_WITHOUT_ECRITURELET_DATELET")
                + self.fichier_table("JOURNAL_WITHOUT_MONTANTDEVISE_IDEVISE"),
                font=self.font,
            ),
            #'fichier3': file_errors('S1_02_01',20),
            "fichier3": self.erreurs_list(
                [
                    72,
                    73,
                    74,
                    75,
                    76,
                    77,
                    78,
                    79,
                    80,
                    81,
                    82,
                    83,
                    84,
                    85,
                    86,
                    87,
                    88,
                    89,
                    90,
                    91,
                ]
            ),  # OK
            "fichier4": self.erreurs_list(
                [96, 97, 98, 99]
            ),  #'fichier4': file_errors_RC(['S1_07_01','S1_07_02','S1_07_03','S1_07_05']), #OK
            "fichier6": self.erreurs_list(
                [39]
            ),  #'fichier6': file_errors('S1_09_01',1), #OK
            "nb_lignes": format(
                int(self.h_tests["nb_lignes_avec_entete"]), ","
            ).replace(",", " "),
            "nb_lignes_noformat": int(self.h_tests["nb_lignes_avec_entete"])
            - 1,
            "nbvalconv": self.t_tests["T_094"],
            "paragraph1": self.display_alimentations()[0],
            "paragraph2": self.display_alimentations2()[0],
            "resultat_comptable": cust_form(self.h_tests["ResultatComptable"]),
            "total_credit": cust_form(self.h_tests["SumCredit"]),
            "total_debit": cust_form(self.h_tests["SumDebit"]),
            "tri_paragraph": bool(self.t_tests["T_001"]),
            "typedebitcredit": bool(int(self.h_tests["header_dc"])),
            "x1": self.display_alimentations()[1],
            "x2": self.display_alimentations2()[1],
            "x3": self.t_tests["T_095"],
            "x6": str(self.t_tests["T_039"]),
            "x8": self.t_tests["T_044"],
            "x9": self.t_tests["T_100"],
            "alimentations1": [
                self.check_alim(
                    "T_058", "JournalCode", self.h_tests["cfg_langue"]
                ),
                self.check_alim(
                    "T_059", "JournalLib", self.h_tests["cfg_langue"]
                ),
                self.check_alim(
                    "T_060", "EcritureNum", self.h_tests["cfg_langue"]
                ),
                self.check_alim(
                    "T_061", "EcritureDate", self.h_tests["cfg_langue"]
                ),
                self.check_alim(
                    "T_062", "CompteNum", self.h_tests["cfg_langue"]
                ),
                self.check_alim(
                    "T_063", "CompteLib", self.h_tests["cfg_langue"]
                ),
                self.check_alim(
                    "T_064", "PieceRef", self.h_tests["cfg_langue"]
                ),
                self.check_alim(
                    "T_065", "PieceDate", self.h_tests["cfg_langue"]
                ),
                self.check_alim(
                    "T_066", "EcritureLib", self.h_tests["cfg_langue"]
                ),
                self.check_alim(
                    "T_071", "ValidDate", self.h_tests["cfg_langue"]
                ),
                self.check_alim(
                    "T_052",
                    "CompauxNum_OR_CompauxLib",
                    self.h_tests["cfg_langue"],
                ),
                self.check_alim(
                    "T_054",
                    "MontantDevise_OR_IDevise",
                    self.h_tests["cfg_langue"],
                ),
                self.check_alim(
                    "T_053",
                    "EcritureLet_Or_DateLet",
                    self.h_tests["cfg_langue"],
                ),
            ],
            "alimentations2": [
                {
                    "nchamp": RichText(
                        "CompauxNum_CompauxLib", font=self.font
                    ),
                    "tchamp": yes_no2(
                        self.tables["JOURNAL_WITHOUT_COMPAUXNUM_COMPAUXLIB"],
                        self.h_tests["cfg_langue"],
                    ),
                    "ali": check_requis(
                        "JOURNAL_WITHOUT_COMPAUXNUM_COMPAUXLIB"
                    ),
                    "id": anomalie2(
                        self.tables["JOURNAL_WITH_COMPAUXNUM_COMPAUXLIB"]
                    ),
                    "bg": check_yn2(
                        self.tables["JOURNAL_WITHOUT_COMPAUXNUM_COMPAUXLIB"]
                    ),
                },
                {
                    "nchamp": RichText("EcritureLet_DateLet", font=self.font),
                    "tchamp": yes_no2(
                        self.tables["JOURNAL_WITHOUT_ECRITURELET_DATELET"],
                        self.h_tests["cfg_langue"],
                    ),
                    "ali": check_requis("JOURNAL_WITHOUT_ECRITURELET_DATELET"),
                    "id": anomalie2(
                        self.tables["JOURNAL_WITH_ECRITURELET_DATELET"]
                    ),
                    "bg": check_yn2(
                        self.tables["JOURNAL_WITHOUT_ECRITURELET_DATELET"]
                    ),
                },
                {
                    "nchamp": RichText(
                        "MontantDevise_IDevise", font=self.font
                    ),
                    "tchamp": yes_no2(
                        self.tables["JOURNAL_WITHOUT_MONTANTDEVISE_IDEVISE"],
                        self.h_tests["cfg_langue"],
                    ),
                    "ali": check_requis(
                        "JOURNAL_WITHOUT_MONTANTDEVISE_IDEVISE"
                    ),
                    "id": anomalie2(
                        self.tables["JOURNAL_WITH_MONTANTDEVISE_IDEVISE"]
                    ),
                    "bg": check_yn2(
                        self.tables["JOURNAL_WITHOUT_MONTANTDEVISE_IDEVISE"]
                    ),
                },
            ],
            "pieceRefSummary" : [
                {"pieceRef": row[0], "NombreEcritures" : row[1],
                 "NombreLignes": row[2], "percentage": cust_form(row[3]) + "%"} for row in self.pieceRefSummary
            ],
            "pieceRefSummaryTotals" : 
                {"NombreEcritures" : self.pieceRefSummaryTotals[0], "NombreLignes": self.pieceRefSummaryTotals[1],
                  "percentage": cust_form(self.pieceRefSummaryTotals[2]) + "%"},

            "pieceDateSummaryTable" : [
                {"pieceDate": row[0], "NombreEcritures" : row[1],
                 "NombreLignes": row[2], "percentage": cust_form(row[3]) + "%"} for row in self.pieceDateSummaryTable
            ],
            "pieceDateSummaryTotals" : 
                {"NombreEcritures" : self.pieceDateSummaryTotals[0], "NombreLignes": self.pieceDateSummaryTotals[1],
                  "percentage": cust_form(self.pieceDateSummaryTotals[2]) + "%"},

            "nonCompliantTab": [
                {"CompteNum": row[0], "CompteLib" : row[1], "Nombre_de_lignes" : row[2],
                "Solde_Cumule" :cust_form(row[3])} for row in self.nonCompliantTab
            ],
            "totalsTab": [
                {"Total_Debit": cust_form(row[0]), "Total_Credit" : cust_form(row[1]),
                "Total_Solde" :cust_form(row[2]), "Total_Montantdevise" : cust_form(row[3])} for row in self.totalsTab
            ],
            "totalsJournalCodeTab": [
                {"Journal_Code" : row[0], "Total_Debit": cust_form(row[1]),
                "Total_Credit" : cust_form(row[2]), "Total_Solde" : cust_form(row[3]),
                "Total_Montantdevise" : cust_form(row[4])} for row in self.totalsJournalCodeTab
                if cust_form(row[3]) != '0,00' or cust_form(row[4]) != '0,00'
            ],
            "totalsEcritureNumTab": self.totalsEcritureNumTab,
            "ecritureDateSummary" : self.EcritureDateSummary,
            "pieceDateSummary" : self.PieceDateSummary,
            "dateLetSummary" : self.DateLetSummary,
            "validDateSummary" : self.ValidDateSummary,
            "journalCodeLibAnomalies" : self.JournalCodeLibAnomalies,
            "compteNumLibAnomalies" : self.CompteNumLibAnomalies,
            "compAuxNumLibAnomalies" : self.CompAuxNumLibAnomalies,
            "journalCodeEcritureNumAnomalies" : self.JournalCodeEcritureNumAnomalies,
            "jCodeENumEcritureDateAnomalies" : self.JCodeENumEcritureDateAnomalies,
            "jCodeENumPieceRefAnomalies" : self.JCodeENumPieceRefAnomalies,
            "jCodeENumPieceDateAnomalies" : self.JCodeENumPieceDateAnomalies,
            "jCodeENumValidDateAnomalies" : self.JCodeENumValidDateAnomalies,
            "date": [
                self.check_date(
                    "EcritureDate",
                    [72, 76, 80, 84, 88],
                    self.h_tests["cfg_langue"],
                ),
                self.check_date(
                    "PieceDate",
                    [73, 77, 81, 85, 89],
                    self.h_tests["cfg_langue"],
                ),
                self.check_date(
                    "DateLet", [74, 78, 82, 86, 90], self.h_tests["cfg_langue"]
                ),
                self.check_date(
                    "ValidDate",
                    [75, 79, 83, 87, 91],
                    self.h_tests["cfg_langue"],
                ),
            ],
            "decimales": [
                self.check_deci(
                    "T_099", "Montantdevise", self.h_tests["cfg_langue"]
                ),
            ],
            "filename": os.path.basename(self.db_name).split(".")[0]
        }


        if int(self.h_tests["header_dc"]) == 1:
            jinja_data["alimentations1"].append(
                self.check_alim(
                    "T_044", "Debit_OR_Credit", self.h_tests["cfg_langue"]
                )
            )
            jinja_data["alimentations1"].append(
                self.check_alim(
                    "T_045", "Debit_AND_Credit", self.h_tests["cfg_langue"]
                )
            )
            jinja_data["S1_07_09"] = self.t_tests["T_051"]
            jinja_data["S1_07_13"] = 0
            jinja_data["decimales"].append(
                self.check_deci("T_096", "Débit", self.h_tests["cfg_langue"])
            )
            jinja_data["decimales"].append(
                self.check_deci("T_097", "Crédit", self.h_tests["cfg_langue"])
            )
            jinja_data["x10"] = 0

        else:

            jinja_data["alimentations1"].append(
                self.check_alim("T_069", "Montant", self.h_tests["cfg_langue"])
            )
            jinja_data["alimentations1"].append(
                self.check_alim("T_070", "Sens", self.h_tests["cfg_langue"])
            )
            jinja_data["S1_07_09"] = 0
            jinja_data["S1_07_13"] = self.t_tests["T_093"]
            jinja_data["decimales"].append(
                self.check_deci("T_098", "Montant", self.h_tests["cfg_langue"])
            )
            jinja_data["x10"] = self.t_tests["T_057"]

        return jinja_data
