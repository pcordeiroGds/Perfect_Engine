from controls.check_filename import is_filename_valid


def test_check_filename():
    assert is_filename_valid("123456789FEC20201231.csv")
    assert not is_filename_valid("12345678FEC20201231.csv")
    assert not is_filename_valid("123456789AEC20201231.csv")
    assert not is_filename_valid("123456789FEC20201131.csv")