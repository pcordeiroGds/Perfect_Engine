from engine.global_constants import GConstants


class Sgbd:
    def __init__(self, file):
        print("Initialise db", file, "in", self.__class__.__name__)
        self.initialize(file)
        self.conn = self.connect(file)
        self.create_functions()

    def connect(self, file):
        raise NotImplementedError

    def create_functions(self):
        raise NotImplementedError

    def close(self):
        self.conn.close()

    def get_tables(self):
        raise NotImplementedError

    def _execute(self, sql, parameters=None, function="execute", commit=True):
        """functions possibles: execute, executemany, executescript"""
        args = [el for el in (sql, parameters) if el is not None]
        cur = self.conn.cursor()
        getattr(cur, function, cur.execute)(*args)
        if commit and sql.upper().startswith(
            ("UPDATE", "INSERT", "DROP", "CREATE")
        ):
            self.commit()
        return cur

    def commit(self):
        self.conn.commit()

    def initialize(self, file):
        pass

    def get_table_info(self, table):
        raise NotImplementedError
