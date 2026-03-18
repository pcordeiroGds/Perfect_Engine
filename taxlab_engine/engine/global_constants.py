from pypattyrn.creational.singleton import Singleton
import json


class GConstants(metaclass=Singleton):
    DB_FILE = "perfect_queue.db"
    CONFIG_FILE = "config.json"
    LOG_FILE = "./logs/perfect.log"
    TAX_RETURN_FILE = "./static/Z_DO_NOT_REMOVE_TAX_RETURN.csv"
    PCG_FILE = "./static/Z_DO_NOT_REMOVE_PCG.txt"
    MAX_FEC_LINES = 1000000  # pour les lignes du fec # max 65K pour Excel
    MAX_ERROR_LINES = 1000000  # pour les fichiers d'erreurs # max 65K pour Excel
    TEST_LIST_AND_NAMES_FILE = (
        "./static/20210226_Perfect_Test_list_and_names.xlsx"
    )
    TEST_LIST_AND_NAMES_FILE_ORDER = (
        "./static/20220712_Perfect_Test_list_and_names.xlsx"
    )
    bdd_connectors = {}

    def __init__(self):
        self.get_config()

    def get_config(self):
        with open(self.CONFIG_FILE, "r") as configfile:
            data = json.load(configfile)
            self.WORKERS = data["workers"]
            self.WORKDIR = data["directory"]
            self.WORKFORMAT = data["file_format"]
