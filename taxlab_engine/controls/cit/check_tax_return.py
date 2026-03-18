import sqlite3
import json
from controls.cit.convert_tax_return_edi import ConvertTaxReturnEDI
from controls.cit.convert_tax_return_pdf import ConvertTaxReturnPDF
from os import listdir
from os.path import isfile, join
from engine.db_connect import Connector


class CheckTaxReturn:
    def __init__(self, file_name, db_name):
        self.file_tax_return = self.find_tax_return(file_name)
        if self.file_tax_return is None:
            return
        elif self.file_tax_return.endswith(".pdf"):
            ConvertTaxReturnPDF(self.file_tax_return, db_name)
        else:
            ConvertTaxReturnEDI(self.file_tax_return, db_name)

        self.compare_tax_return(db_name)

    def find_tax_return(self, file_name):
        with open("config.json", "r") as configfile:
            data = json.load(configfile)
        files = [
            f
            for f in listdir(data["directory"])
            if isfile(join(data["directory"], f))
        ]
        for file in files:
            if file.endswith(".EDI") or file.endswith(".edi"):
                file_edi = data + file
                return file_edi
            else:
                return None

    def compare_tax_return(self, db_name):
        query = """CREATE TABLE TAX_RETURN_CHECK AS
         SELECT * FROM
(SELECT
        CASE WHEN TAX_RETURN_CONSOLIDATION.Formulaire IS NOT NULL THEN TAX_RETURN_CONSOLIDATION.Formulaire ELSE TAX_RETURN_PBC.Formulaire END AS Formulaire,
        CASE WHEN TAX_RETURN_CONSOLIDATION.Intitule IS NOT NULL THEN TAX_RETURN_CONSOLIDATION.Intitule ELSE TAX_RETURN_PBC.Intitule END AS Intitule,
        TAX_RETURN_CONSOLIDATION.Libelle,
        CASE WHEN TAX_RETURN_CONSOLIDATION.Valeur IS NOT NULL THEN TAX_RETURN_CONSOLIDATION.Valeur ELSE 0 END AS Valeur_FEC,
        CASE WHEN TAX_RETURN_PBC.Valeur IS NOT NULL THEN TAX_RETURN_PBC.Valeur ELSE 0 END AS Valeur_Tax_Return,
        CASE WHEN TAX_RETURN_CONSOLIDATION.Valeur IS NOT NULL THEN TAX_RETURN_CONSOLIDATION.Valeur ELSE 0 END - CASE WHEN TAX_RETURN_PBC.Valeur IS NOT NULL THEN TAX_RETURN_PBC.Valeur ELSE 0 END AS Gaps
        FROM TAX_RETURN_CONSOLIDATION LEFT JOIN TAX_RETURN_PBC ON TAX_RETURN_CONSOLIDATION.Formulaire=TAX_RETURN_PBC.Formulaire AND TAX_RETURN_CONSOLIDATION.Intitule=TAX_RETURN_PBC.Intitule
UNION ALL
SELECT
        TAX_RETURN_PBC.Formulaire AS Formulaire,
        TAX_RETURN_PBC.Intitule AS Intitule,
        (SELECT Libellé_rubrique_débit FROM Z_DO_NOT_REMOVE_TAX_RETURN WHERE Formulaire_débit = TAX_RETURN_PBC.Formulaire AND Code_rubrique_débit = TAX_RETURN_PBC.Intitule LIMIT 1) AS Libelle,
        0 AS Valeur_FEC,
        TAX_RETURN_PBC.Valeur AS Valeur_Tax_Return,
        -TAX_RETURN_PBC.Valeur AS Gaps
        FROM TAX_RETURN_PBC LEFT JOIN TAX_RETURN_CONSOLIDATION ON TAX_RETURN_CONSOLIDATION.Formulaire=TAX_RETURN_PBC.Formulaire AND TAX_RETURN_CONSOLIDATION.Intitule=TAX_RETURN_PBC.Intitule WHERE TAX_RETURN_CONSOLIDATION.Formulaire IS NULL AND (TAX_RETURN_PBC.Formulaire, TAX_RETURN_PBC.Intitule) IN (SELECT DISTINCT Formulaire_débit, Code_rubrique_débit FROM Z_DO_NOT_REMOVE_TAX_RETURN UNION ALL SELECT DISTINCT Formulaire_crédit, Code_rubrique_crédit FROM Z_DO_NOT_REMOVE_TAX_RETURN)) ORDER BY Formulaire, Intitule"""
        with Connector(db_name) as conn:
            conn.execute(query)
