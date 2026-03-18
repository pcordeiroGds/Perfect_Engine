from engine.bdd.memory import Memory
from engine.bdd.postgres import Postgres
from engine.bdd.sqlite import Sqlite
from engine.global_constants import GConstants


class Connector:
    MAPPING_STRATEGY = {
        "Sqlite": Sqlite,
        "Postgres": Postgres,
        "Memory": Memory,
    }

    def __init__(self, file, strategy="Memory"):
        self.file = file
        if self.file not in GConstants().bdd_connectors:
            self._strategy = self.MAPPING_STRATEGY[strategy]
            self.conn = self._strategy(self.file)
            # self.initialize(self.file)

            GConstants().bdd_connectors[self.file] = self.conn
        else:
            self.conn = GConstants().bdd_connectors[self.file]

    def __enter__(self):
        return self

    def __exit__(self, type, value, traceback):
        pass
        # self.close()

    def close(self):
        self.conn.close()
        del GConstants().bdd_connectors[self.file]

    def execute(self, sql, parameters=None, commit=True, locales={}):
        return self.conn._execute(
            sql.format(**locales), parameters, "execute", commit
        )

    def executescript(self, sql, commit=True, locales={}):
        return self.conn._execute(
            sql.format(**locales), None, "executescript", commit
        )

    def executemany(self, sql, parameters=None, commit=True):
        return self.conn._execute(sql, parameters, "executemany", commit)

    def commit(self):
        self.conn.commit()

    def get_tables(self):
        return self.conn.get_tables()

    # def initialize(self, file):
    #     self.conn.initialize(file)

    def get_table_info(self, table):
        return self.conn.get_table_info(table)
