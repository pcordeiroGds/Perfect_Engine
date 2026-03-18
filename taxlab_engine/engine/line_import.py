#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""This module checks the AEF lines."""

import datetime
import re
from typing import Dict

from controls.check_file_structure import check_encoding


def datex(date: str) -> str:
    """Converts strings to dates, 2 tests."""
    sdate = date.strip()
    try:
        datevalue = datetime.datetime.strptime(sdate, "%Y%m%d").strftime(
            "%Y-%m-%d"
        )
    except ValueError:
        datevalue = ""
    return datevalue


class LineImport:
    """One instance per line."""

    # __slots__ = ["header", "info", "fields", "map", "amounts", "newdates"]

    def __init__(self, fecline: bytes, header: Dict) -> None:
        """Variable INFO contains the line attributes."""
        self.header = header
        self.info: Dict = {}
        self.info["digits"] = 0
        self.info["length"] = len(fecline)
        self.info["emptyline"] = False

        self.info["encoding"] = header["encod_ok"]
        if self.info["encoding"]:
            try:
                line, eol = re.subn(
                    self.header["eol_regex"],
                    "",
                    fecline.decode(self.header["codec"]),
                )
            except UnicodeDecodeError:
                line, eol = re.subn(self.header["eol_regex"], "",
                                    fecline.decode(self.header["codec"], errors='ignore'), )
            if line == "":
                self.info["emptyline"] = True
            self.info["eol"] = bool(eol != 0)
            # if self.info['eol']:
            self.fields = line.split(self.header["delimiter"])
            self.info["count"] = bool(
                len(self.fields) == self.header["field_count"]
            )
            if self.info["count"]:
                self.map = self.mapping()
                self.amounts: Dict[str, int] = {
                    "Montantdevise": self.format_num(
                        self.map["Montantdevise"], self.info
                    )
                }
                if self.header["dc"]:
                    self.process_debit_credit()
                else:
                    self.process_montant_sens()
                self.newdates: Dict[str, str] = {
                    "EcritureDate": datex(self.map["EcritureDate"]),
                    "PieceDate": datex(self.map["PieceDate"]),
                    "DateLet": datex(self.map["DateLet"]),
                    "ValidDate": datex(self.map["ValidDate"]),
                }
            # else:
            #    self.info['count'] = False
        else:
            self.info["eol"] = False
            self.info["count"] = False

        if not self.info["count"]:
            self.map = {
                **{x: "" for x in self.header["map"]},
                "Debit": "",
                "Credit": "",
                "Montant": "",
                "Sens": "",
            }
            self.amounts = {
                "Debit": 0,
                "Credit": 0,
                "Montant": 0,
                "Montantdevise": 0,
            }
            self.newdates = {
                "EcritureDate": "",
                "PieceDate": "",
                "DateLet": "",
                "ValidDate": "",
            }

    @staticmethod
    def format_num(number: str, info: dict) -> int:
        """Converts strings to 100*numbers, 3 tests."""
        snumber = number.strip().replace(",", ".").replace(" ", "")
        parts = snumber.split(".")
        try:
            if len(parts) == 2 and len(parts[1].rstrip("0")) > info["digits"]:
                info["digits"] = len(parts[1].rstrip("0"))
            return int(round(100 * float(snumber), 0))
        except ValueError:
            return 0

    def mapping(self) -> Dict[str, str]:
        """Line mapping, 6 tests."""
        mapped_fields: Dict[str, str] = {
            "Montant": "",
            "Sens": "",
            "Debit": "",
            "Credit": "",
        }
        mapping: Dict[str, int] = self.header["map"]
        for field in mapping:
            mapped_fields[field] = self.fields[mapping[field]]
        return mapped_fields

    def process_montant_sens(self) -> None:
        """Builds Amounts array when MS, 15 tests."""
        if self.map["Sens"].strip() in ("d", "D", "-1"):
            self.amounts["Debit"] = self.format_num(
                self.map["Montant"], self.info
            )
            self.amounts["Credit"] = 0
            self.amounts["Montant"] = self.format_num(
                self.map["Montant"], self.info
            )
        elif self.map["Sens"].strip() in ("c", "C", "+1"):
            self.amounts["Credit"] = self.format_num(
                self.map["Montant"], self.info
            )
            self.amounts["Debit"] = 0
            self.amounts["Montant"] = -self.format_num(
                self.map["Montant"], self.info
            )
        else:
            self.amounts["Debit"] = 0
            self.amounts["Credit"] = 0
            self.amounts["Montant"] = 0

    def process_debit_credit(self) -> None:
        """Builds Amounts array when DC, 8 tests."""
        self.amounts["Debit"] = self.format_num(self.map["Debit"], self.info)
        self.amounts["Credit"] = self.format_num(self.map["Credit"], self.info)

        if self.amounts["Debit"] != 0:
            self.amounts["Montant"] = self.format_num(
                self.map["Debit"], self.info
            )
        else:
            self.amounts["Montant"] = -self.format_num(
                self.map["Credit"], self.info
            )
