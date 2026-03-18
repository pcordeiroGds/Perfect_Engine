#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""This module checks the headerline only."""

import re
from typing import List, Dict
from controls.check_file_structure import (
    check_bom,
    get_delimiter,
    check_eol,
    decode_line,
    delimiter_ok,
    eol_ok,
    find_encoding,
    check_encoding,
)
from engine.log import timeit


class CheckHeader:
    """The below field order is important for the mapping method."""

    REQUIRED_FIELDS = (
        "JournalCode",
        "JournalLib",
        "EcritureNum",
        "EcritureDate",
        "CompteNum",
        "CompteLib",
        "CompAuxNum",
        "CompAuxLib",
        "PieceRef",
        "PieceDate",
        "EcritureLib",
        "Montant",
        "Sens",
        "Debit",
        "Credit",
        "EcritureLet",
        "DateLet",
        "ValidDate",
        "Montantdevise",
        "Idevise",
    )
    REQUIRED_LOWER = tuple([x.lower() for x in list(REQUIRED_FIELDS)])
    # FEC_ENCODING = 'iso-8859-15'

    @timeit
    def __init__(self, fecfile: str, firstline: bytes) -> None:
        """check_values contains all the header information."""
        # @TODO: I do not understand why the fec_encoding is always 'iso-8859-15'
        # self.FEC_ENCODING: str = 'iso-8859-15'
        self.fecfile = fecfile
        self.FEC_ENCODING = find_encoding(fecfile)
        self.check_values: Dict = {}

        self.check_values["encod_ok"] = check_encoding(self.FEC_ENCODING)
        # if not self.check_values["encod_ok"]:
        #     return

        self.check_values["codec"] = self.FEC_ENCODING
        self.check_values["bom_ok"] = not check_bom(firstline)
        self.decoded_line = decode_line(
            firstline, self.check_values["bom_ok"], self.FEC_ENCODING
        )

        self.check_values["eol_ok"] = eol_ok(self.decoded_line)
        if not self.check_values["eol_ok"]:
            return

        self.check_values["eol"] = check_eol(firstline)
        self.check_values["eol_regex"] = re.compile(self.check_values["eol"])
        self.headerline: str = self.get_headerline(
            self.decoded_line, self.check_values["eol"]
        )

        self.check_values["delim_ok"] = delimiter_ok(self.headerline)
        if not self.check_values["delim_ok"]:
            return

        self.check_values["delimiter"] = get_delimiter(self.headerline)
        self.fields_lower = tuple(
            [field.lower().strip() for field in self.get_fields()]
        )
        self.check_values["field_count"] = self.count_fields()
        self.check_values["no_duplicates"] = self.check_no_duplicated_fields()
        self.check_values["case_errors"] = self.check_fields_case()
        self.check_values["extra_fields"] = self.check_extra()

        self.check_values["dcms_ok"] = self.dcms_ok()
        if not self.check_values["dcms_ok"]:
            return

        self.check_values["dc"] = self.check_debitcredit()
        self.check_values["missing"] = self.check_missing()
        # self.check_values['missing'] = self.check_missing2()

        if bool(self.check_values["missing"]):
            return

        self.check_values["order"] = self.check_order()
        self.check_values["map"] = self.check_mapping()
        self.original_header()

    def dcms_ok(self) -> bool:
        """Returns True if complies w/ DC or MS, 6 tests."""
        return bool(
            re.search(
                r"(?i)^(?=.*(debit.+credit|credit.+debit))(?!.*(montant[^d]|sens)).*|^(?=.*(montant.+sens|sens.+montant))(?!.*(credit|debit)).*",
                self.headerline,
            )
        )

    def check_debitcredit(self) -> bool:
        """Returns True if DC, 5 tests."""
        return bool(
            re.search(
                r"(?i)^(?=.*(debit.+credit|credit.+debit))(?!.*(montant[^d]|sens)).*",
                self.headerline,
            )
        )

    def get_fields(self) -> List[str]:
        """Returns fields, 2 tests."""
        return self.headerline.split(self.check_values["delimiter"])

    def count_fields(self) -> int:
        """Counts fields, 1 test."""
        return len(self.fields_lower)

    def get_headerline(self, decoded_line, eol):
        return re.compile(eol).sub("", decoded_line)

    def check_missing(self) -> List[str]:
        """Checks missing fields, 5 tests."""
        missing = []
        for field in self.REQUIRED_FIELDS:
            if (
                self.check_values["dc"] is False
                and field not in ("Debit", "Credit")
            ) or (
                self.check_values["dc"] is True
                and field not in ("Montant", "Sens")
            ):
                if field.lower() not in self.fields_lower:
                    missing.append(field)
        return missing

    def check_fields_case(self) -> List[str]:
        """Checks field case, 2 tests."""
        case_errors = []
        for field in self.get_fields():
            if (
                field not in self.REQUIRED_FIELDS
                and field.lower() in self.REQUIRED_LOWER
            ):
                idx = self.REQUIRED_LOWER.index(field.lower())
                case_errors.append(self.REQUIRED_FIELDS[idx])
        return case_errors

    def check_extra(self) -> List[str]:
        """
        Extract additional fields
        Nouvelle version suite réunion décembre 2019.
        """
        return [field.strip() for field in self.get_fields()[18:]]

    def check_order(self) -> bool:
        """Checks field order, 4 tests."""
        return bool(
            self.fields_lower[0] == "journalcode"
            and self.fields_lower[1] == "journallib"
            and self.fields_lower[2] == "ecriturenum"
            and self.fields_lower[3] == "ecrituredate"
            and self.fields_lower[4] == "comptenum"
            and self.fields_lower[5] == "comptelib"
            and self.fields_lower[6] == "compauxnum"
            and self.fields_lower[7] == "compauxlib"
            and self.fields_lower[8] == "pieceref"
            and self.fields_lower[9] == "piecedate"
            and self.fields_lower[10] == "ecriturelib"
            and self.fields_lower[13] == "ecriturelet"
            and self.fields_lower[14] == "datelet"
            and self.fields_lower[15] == "validdate"
            and self.fields_lower[16] == "montantdevise"
            and self.fields_lower[17] == "idevise"
            and (
                (
                    self.fields_lower[11] == "montant"
                    and self.fields_lower[12] == "sens"
                )
                or (
                    self.fields_lower[11] == "debit"
                    and self.fields_lower[12] == "credit"
                )
            )
        )

    def check_no_duplicated_fields(self) -> bool:
        """Returns True if duplicate fields, 2 tests."""
        return len(self.fields_lower) == len(set(self.fields_lower))

    def check_mapping(self) -> Dict[str, int]:
        """Field mapping as a dictionnary, 6 tests."""
        mapping = {}
        for field in self.REQUIRED_FIELDS:
            try:
                mapping[field] = self.fields_lower.index(field.lower())
            except ValueError:
                pass
        return mapping

    def original_header(self) -> None:
        """Field naming reporting"""
        self.check_values["all_conform"] = True
        for num, field in enumerate(self.get_fields()):

            if num == 18:
                break
            self.check_values["original_" + str(num)] = field.strip()

            try:
                self.check_values["conforme_" + str(num)] = (
                    num == self.check_values["map"][field.strip()]
                )
            except KeyError:
                self.check_values["conforme_" + str(num)] = False

            if not self.check_values["conforme_" + str(num)]:
                self.check_values["all_conform"] = False
