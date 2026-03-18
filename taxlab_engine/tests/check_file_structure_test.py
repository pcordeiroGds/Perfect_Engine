from controls.check_file_structure import (
    check_bom, check_eol, decode_line, delimiter_ok, encod_ok, find_encoding, 
    get_delimiter, eol_ok)
import cchardet as chardet
import pytest


def get_encoding(data):
    return chardet.detect(data)['encoding']

@pytest.mark.parametrize("data,expected", [(b'abc\n', '\n'), (b'def\r\n', '\r\n'), (b'ijk\r', '\r')])
def test_check_eol(data, expected):
    assert check_eol(data) == expected

@pytest.mark.parametrize("data,expected", [('abc\n', True), ('def\r\n', True), ('ijk\r', True), ('def', False)])
def test_eol_ok(data, expected):
    assert eol_ok(data) == expected

@pytest.mark.parametrize("data,expected", [(b"\xEF\xBB\xBFABCD\n", True), (b"ABCD\n", False)])
def test_check_bom(data, expected):
    # The BOM is accepted in the decree A47AI
    assert check_bom(data) == expected


@pytest.mark.parametrize(
    "data,expected", 
    [('utf8', True), 
     ('utf-8-sig', True), 
     ('cp1252', True),
     ('iso-8859-15', True),
     ('utf16', False),
     ('utf-16le', False)
     ])
def test_encod_ok(data, expected):
    assert encod_ok("a&é'(-è_çà)".encode(data), 'iso-8859-15') == expected


@pytest.mark.parametrize(
    "encoding,bom_ok,expected", 
    [('utf8', True, True), 
     ('utf-8-sig', False, True), 
     ('cp1252', True, True),
     ('iso-8859-15', True, True),
     ])
def test_decode_line(encoding, bom_ok, expected):
    # The fec_encoding is always 'iso-8859-15' in check_header
    assert (decode_line("a&é'(-è_çà)".encode(encoding), bom_ok, 'iso-8859-15') == "a&é'(-è_çà)") == expected


@pytest.mark.parametrize(
    "data,expected", 
    [('a\tb\tc', True), 
     ('a;b;c', False), 
     ('a|b|c', True),
     ('a|b|c\td', False),
     ('a,b,c', False),
     ])
def test_delimiter_ok(data, expected):
    assert delimiter_ok(data) == expected

@pytest.mark.parametrize(
    "data,expected", 
    [('a\tb\tc', '\t'), 
     ('a;b;c', None), 
     ('a|b|c', '|'),
     ('a\tb|c|d', None),
     ('a,b,c', None),
     ])
def test_get_delimiter(data, expected):
    assert get_delimiter(data) == expected

@pytest.mark.parametrize(
    "file,expected", 
    [('tests/data/cp1252.txt', True), 
     ('tests/data/utf8.txt', True), 
     ('tests/data/utf16.txt', False)
     ])
def test_find_encoding(file, expected):
    assert find_encoding(file, 'iso-8859-15') == expected