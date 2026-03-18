from service.daemon import Daemon
from engine.db_connect import Connector


def change_queue():
    from os import remove
    from shutil import copyfile

    try:
        remove("perfect_queue.db")
    except:
        pass
    copyfile("perfect_queue - Copy.db", "perfect_queue.db")



if __name__ == "__main__":
    #change_queue()
    Daemon()
