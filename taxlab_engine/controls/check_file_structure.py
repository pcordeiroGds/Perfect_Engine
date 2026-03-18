import re
from typing import List, Dict
from itertools import islice
import cchardet


def find_encoding(fecfile: str):
    rawdata = open(fecfile, "rb").read(100000)
    encoding = cchardet.detect(rawdata)["encoding"]
    if encoding.lower() == "ascii":
        encoding = "iso-8859-15"
    return encoding


def check_encoding(encoding: str) -> bool:
    """Checks line encoding, 2 tests."""
    return (
        encoding.lower()
        in (
            "windows-1252",
            "utf-8",
            "utf-8-sig"
        )
        or encoding.lower().startswith("iso-8859")
    )


def check_eol(line: bytes) -> str:
    """Returns EOL type, 3 tests."""
    if re.search(rb"\r\n$", line) is not None:
        return "\\r\\n"
    elif re.search(rb"\n$", line) is not None:
        return "\\n"
    elif re.search(rb"\r$", line) is not None:
        return "\\r"


def eol_ok(decoded_line: str) -> bool:
    """T/F EOL, 4 tests."""
    return bool(re.search(r"\r\n$|\n$|\r$", decoded_line))


def check_bom(line: bytes) -> bool:
    """Checks BOM, 2 tests.
    Important: return True => BOM
    """
    try:
        encoding = cchardet.detect(line)['encoding'].lower()
        return bool(encoding == "utf-8-sig")
    except UnicodeDecodeError:
        return False


def decode_line(line: bytes, bom_ok: bool, fec_encoding: str) -> str:
    """Line decoding, 2 tests."""
    if not bom_ok:
        fec_encoding = "utf-8-sig"
    return line.decode(fec_encoding)


def delimiter_ok(headerline) -> bool:
    """Delimiting, 6 tests."""
    return bool(
        re.search(
            r"^(?=.*\|)(?!.*[\t]).*|^(?=.*)(?!.*[\t\|]).*|^(?=.*\t)(?!.*[\|]).*",
            headerline,
        )
    )  # pylint: disable=line-too-long


def get_delimiter(headerline) -> str:
    """Delimiter, 6 tests."""
    if "|" in headerline:
        return "|"
    elif "\t" in headerline:
        return "\t"
    # elif ';' in headerline:
    #     return ';'
    # No delimiter accepted detected
