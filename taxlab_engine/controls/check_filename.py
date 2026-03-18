import re
from datetime import datetime


def is_filename_valid(filename):
    if not bool(re.search(r'^\d{9}FEC(20[12]\d(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01]))(\.[A-Za-z]+)?$', filename)):
        return False
    try:
        datetime(int(filename[12:16]), int(filename[16:18]), int(filename[18:20]))
    except ValueError:
        return False  
    return True