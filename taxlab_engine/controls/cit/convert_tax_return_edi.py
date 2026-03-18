import csv
import sys
import os
import re
from engine.db_connect import Connector


class ConvertTaxReturnEDI:
    REGEX = re.compile(
        r"([0-9A-Z]{2})([A-Z]{3})'[A-Z\+]+:([0-9]+)(:::65){0,1}['A-Z]+\+\+[0-9]+'[A-Z]+\+\+([A-Z0-9\-]+)"
    )

    def __init__(self, filename, db_name=None):
        self.filename = filename
        self.db_name = db_name
        data = self.get_file()
        self.get_file()
        self.analyse_data()

    def get_file(self):
        if not os.path.isfile(self.filename):
            raise FileNotFoundError(
                "The file doesn't exist {}".format(self.filename)
            )
        with open(self.filename) as file:
            return file.read()

    def analyse_data(self):
        data = self.get_file()
        matches = re.findall(self.REGEX, data)
        tuple_data = sorted(matches, key=lambda x: (x[4], x[0], x[2], x[1]))
        list_data = [list(el) for el in tuple_data]
        self.to_csv(list_data)
        if getattr(self, "db_name", None) is not None:
            self.to_bdd()

    def to_csv(self, list_data):
        with open(self.filename + ".csv", "w") as file:
            file.write("Intitule,Categorie,Valeur,Formulaire\n")
            for i in range(len(list_data)):
                if list_data[i][3] != "":
                    list_data[i][2] = str(-int(list_data[i][2]))
                del list_data[i][3]
            writer = csv.writer(file)
            writer.writerows(list_data)

    def to_bdd(self):
        with Connector(self.db_name) as conn:
            conn.execute("DROP TABLE IF EXISTS TAX_RETURN_PBC")
            conn.execute(
                "CREATE TABLE TAX_RETURN_PBC (Intitule,Valeur,Formulaire)"
            )
            with open(self.filename + ".csv", "r") as f:
                dict_reader = csv.DictReader(f)
                to_db = [
                    (i["Intitule"], i["Valeur"], i["Formulaire"])
                    for i in dict_reader
                    if i["Categorie"] == "MOA"
                ]
            conn.executemany(
                "INSERT INTO TAX_RETURN_PBC (Intitule,Valeur,Formulaire) VALUES (?, ?, ?)",
                to_db,
            )


if __name__ == "__main__":
    edi = ConvertTaxReturnEDI(sys.argv[1], sys.argv[2])
    # ConvertEDI('./data/demo_sas_19_STD_001_2020-01-07-218_TEST2.EDI')
