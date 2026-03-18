import logging
from logging.handlers import RotatingFileHandler
from engine.global_constants import GConstants
from time import time
import os


def log_event(event: str, jobid: int) -> None:
    """Logs events in perfect.log"""

    Log().warning(f"{jobid} {event}")

class FileLog:

    _logger = None
    
    def __init__(self, db_name):
        self.log_file = os.path.join(
        os.path.dirname(db_name),
        os.path.basename(db_name).split(".")[0] + ".log",
        )

        if self._logger is None:
            self._logger = logging.getLogger()
            self._logger.setLevel(logging.WARNING)
            formatter_file = logging.Formatter(
                "%(asctime)s :: %(levelname)s :: %(message)s"
            )

            self._file_handler = RotatingFileHandler(self.log_file, "a", 1000000, 0)
            self._file_handler.setLevel(logging.WARNING)
            self._file_handler.setFormatter(formatter_file)
            self._logger.addHandler(self._file_handler)
    

    def msg(self, level, msg):
        """
        manage the log message with the level of the message
        :param level:
            The level of the message [DEBUG/INFO/WARNING/ERROR/CRITICAL]
        :type level: Int (ex: logging.DEBUG/INFO/WARNING/ERROR/CRITICAL)
        :param msg: The message of the log
        :type msg: String
        """
        self._logger.log(level, msg)

    def warning(self, msg):
        """
        manage the log message with the level WARNING
        :param msg: The message of the log
        :type msg: String
        """
        self.msg(logging.WARNING, msg)


class Log:
    """
    Manage logging informations at differents levels
    into a trace file and the console
    """

    _instance = None
    _logger = None

    def __new__(cls, *args, **kwargs):
        """
        Create a singleton
        """
        if not cls._instance:
            cls._instance = super(Log, cls).__new__(cls, *args, **kwargs)
        return cls._instance

    def __init__(
        self,
        level_file=logging.WARNING,
        level_console=logging.WARNING,
    ):
        """
        Create a logger which contains 2 handler:
        1 which write in the trace file and 1 other which write in the console.
        Both of them are of the format:
        formateur = (Date + Time [ex:yyyy-mm-dd hh:mm:ss,ms ] ::
        level_message [ex:warning] :: message[ex:warning message])
        RotatingFileHandler: Add log in the file (filename)
            with the append mode ('a') of max size 1Mo (1000000) and with 0 backup

        :param level_file:
            The minimum level of the message insert in the file
            [Ex: if the level written is DEBUG,
            all the level messages up to or egal to 'Debug' will be noticed]
        :type level_file: int (ex: logging.DEBUG/INFO/WARNING/ERROR/CRITICAL)
        :param level_console:
            The minimum level of the message insert in the console
            [Ex: if the level written is DEBUG,
            all the level messages up to or egal to 'Debug' will be noticed]
        :type level_console:
            int (ex: logging.DEBUG/INFO/WARNING/ERROR/CRITICAL)
        :param filename: The filename where the handler will write in it
        :type filename: String
        """
        if self._logger is None:
            self.constants = GConstants()
            filename = self.constants.LOG_FILE
            self._logger = logging.getLogger()
            self._logger.setLevel(min(level_file, level_console))
            formatter_file = logging.Formatter(
                "%(asctime)s :: %(levelname)s :: %(message)s"
            )
            formatter_console = logging.Formatter(
                "s%(asctime)s - %(message)s",
                datefmt=None,
                # reset=True,
            )
            # formatter_console = logging.Formatter(
            #     '%(asctime)s - %(message)s')
            self._file_handler = RotatingFileHandler(filename, "a", 1000000, 0)
            self._file_handler.setLevel(level_file)
            self._file_handler.setFormatter(formatter_file)
            self._logger.addHandler(self._file_handler)

            self._stream_handler = logging.StreamHandler()
            self._stream_handler.setLevel(level_console)
            self._stream_handler.setFormatter(formatter_console)
            self._logger.addHandler(self._stream_handler)

    def msg(self, level, msg):
        """
        manage the log message with the level of the message
        :param level:
            The level of the message [DEBUG/INFO/WARNING/ERROR/CRITICAL]
        :type level: Int (ex: logging.DEBUG/INFO/WARNING/ERROR/CRITICAL)
        :param msg: The message of the log
        :type msg: String
        """
        self._logger.log(level, msg)

    def info(self, msg):
        """
        manage the log message with the level INFO
        :param msg: The message of the log
        :type msg: String
        """
        self.msg(logging.INFO, msg)

    def debug(self, msg):
        """
        manage the log message with the level DEBUG
        :param msg: The message of the log
        :type msg: String
        """
        self.msg(logging.DEBUG, msg)

    def warning(self, msg):
        """
        manage the log message with the level WARNING
        :param msg: The message of the log
        :type msg: String
        """
        self.msg(logging.WARNING, msg)

    def error(self, msg):
        """
        manage the log message with the level ERROR
        :param msg: The message of the log
        :type msg: String
        """
        self.msg(logging.ERROR, msg)

    def critical(self, msg):
        """
        manage the log message with the level CRITICAL
        :param msg: The message of the log
        :type msg: String
        """
        self.msg(logging.CRITICAL, msg)


def timeit(func):
    # This function shows the execution time of
    # the function object passed
    if False:

        def wrap_func(*args, **kwargs):
            filename = "log_time.csv"
            if not os.path.isfile(filename):
                with open(filename, "a") as file:
                    file.write("Status;Function name;Args;Time (s)\n")
            t1 = time()
            # with open(filename, "a") as file:
            #     file.write(
            #         f"begin;{func.__name__!r};{args};{t1:.4f}\n"
            #     )
            result = func(*args, **kwargs)
            t2 = time()
            with open(filename, "a") as file:
                # file.write(
                #     f"end;{func.__name__!r};{args};{t2:.4f}\n"
                # )
                file.write(f"total;{func.__name__!r};{args};{(t2-t1):.4f}\n")
            return result

        return wrap_func
    else:
        return func
