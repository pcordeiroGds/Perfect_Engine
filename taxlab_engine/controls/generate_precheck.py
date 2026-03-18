"""This module create a JSON from the SQLite DB"""

import os
import sqlite3
import datetime
from typing import Dict
from docxtpl import DocxTemplate, RichText  # type: ignore
from engine.log import timeit
from engine.db_connect import Connector


@timeit
def create_report(json_data: Dict, template: str, file_save: str) -> None:
    """Creates the report"""
    tpl = DocxTemplate(template)
    tpl.render(json_data)
    tpl.save(file_save)


def format_date(datestr: str) -> str:
    """Formater les dates pour affichage"""
    return datestr[6:8] + "/" + datestr[4:6] + "/" + datestr[0:4]


def cust_form(strnumber: str) -> str:
    """Format numbers to string"""
    return format(float(strnumber), ",.2f").replace(",", " ").replace(".", ",")


class PrecheckJSON:
    """Class to connect the DB and the report"""

    font = "EYInterstate"

    def __init__(self, db_name: str):

        self.db_name = db_name
        self.h_tests = self.get_tests()

        jinja_data = self.create_json()
        template2use = self.det_template()
        self.file2create = self.det_reportname()

        # create_report(jinja_data, template2use, self.file2create)

    @timeit
    def get_tests(self) -> Dict[str, str]:
        """Obtient les résultats de la table TESTS"""
        with Connector(self.db_name) as conn:
            alltests = conn.execute(
                "SELECT testname,testresult FROM PRECHECK_STRUCTURE_TOTAUX"
            ).fetchall()
        testdict = {}
        for row in alltests:
            testdict[row[0]] = row[1]
        return testdict

    def det_template(self) -> str:
        """Get the template to use"""
        if self.h_tests["cfg_langue"].lower().startswith("fr"):
            template2use = "templates/PRECHECK_FR.docx"
        else:
            template2use = "templates/PRECHECK_EN.docx"
        return template2use

    def det_reportname(self) -> str:
        """Generates the report name"""
        if self.h_tests["cfg_langue"].lower().startswith("fr"):
            middle = "_precheckFR_"
        else:
            middle = "_precheckEN_"
        workdir = os.path.dirname(self.db_name)
        return os.path.join(
            workdir,
            datetime.datetime.today().strftime("%Y%m%d_")
            + self.h_tests["cfg_nom_societe"]
            + middle
            + self.h_tests["cfg_date_cloture"]
            + ".docx",
        )

    @timeit
    def create_json(self) -> Dict:
        """Produit le JSON utilisé par Jinja"""
        jinja_data = {
            "infos": self.h_tests,
            "n_societe": self.h_tests["cfg_nom_societe"],
            "n_societe1": RichText(
                self.h_tests["cfg_nom_societe"],
                font=self.font,
                size="24",
                bold=True,
            ),
            "nom_date": datetime.datetime.today().strftime("%d/%m/%Y"),
            "date_ouverture": format_date(self.h_tests["cfg_date_ouverture"]),
            "date_cloture": format_date(self.h_tests["cfg_date_cloture"]),
            "report_nouveau": self.h_tests["cfg_report_nouveau"],
            "langue": self.h_tests["cfg_langue"],
            "n_fichier": self.h_tests["filename"],
        }
        if self.h_tests["cfg_langue"] == "en":
            if (
                "header_errors" in self.h_tests.keys()
                and self.h_tests["header_errors"]
            ):
                jinja_data["header_errors"] = self.h_tests["header_errors"]
            if (
                "champs_errors" in self.h_tests.keys()
                and self.h_tests["champs_errors"]
            ):
                jinja_data["champs_errors"] = self.h_tests["champs_errors"]
        else:
            if (
                "header_errors_fr" in self.h_tests.keys()
                and self.h_tests["header_errors_fr"]
            ):
                jinja_data["header_errors"] = self.h_tests["header_errors_fr"]
            if (
                "champs_errors_fr" in self.h_tests.keys()
                and self.h_tests["champs_errors_fr"]
            ):
                jinja_data["champs_errors"] = self.h_tests["champs_errors_fr"]
        if "nb_lignes_avec_entete" in self.h_tests:
            jinja_data["nb_lignes"] = format(
                int(self.h_tests["nb_lignes_avec_entete"]) - 1, ","
            ).replace(",", " ")

        return jinja_data
