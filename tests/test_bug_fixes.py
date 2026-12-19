#!/usr/bin/python
# -*- encoding: utf-8 -*-
import io
import os
import zipfile

import psutil
import pyexcel as pe
import pytest

from pyexcel_odsr import get_data

IN_TRAVIS = "TRAVIS" in os.environ


def test_bug_fix_for_issue_1():
    data = get_data(get_fixtures("repeated.ods"), library="pyexcel-odsr")
    assert data["Sheet1"] == [["repeated", "repeated", "repeated", "repeated"]]


def test_issue_14():
    # pyexcel issue 61
    test_file = "issue_61.ods"
    data = get_data(
        get_fixtures(test_file), skip_empty_rows=True, library="pyexcel-odsr"
    )
    assert data["S-LMC"] == [["aaa"], [0]]


def test_issue_1():
    test_file = "12_day_as_time.ods"
    data = get_data(
        get_fixtures(test_file), skip_empty_rows=True, library="pyexcel-odsr"
    )
    assert data["Sheet1"][0][0].days == 12


def test_issue_2():
    test_file = "multinode-in-a-p.ods"
    data = get_data(
        get_fixtures(test_file), skip_empty_rows=True, library="pyexcel-odsr"
    )
    assert data["product.template"][1][1] == "PRODUCT NAME PMP"


def test_issue_83_ods_file_handle():
    # this proves that odfpy
    # does not leave a file handle open at all
    proc = psutil.Process()
    test_file = get_fixtures("multinode-in-a-p.ods")
    open_files_l1 = proc.open_files()

    # start with a csv file
    data = pe.iget_array(file_name=test_file, library="pyexcel-odsr")
    open_files_l2 = proc.open_files()
    delta = len(open_files_l2) - len(open_files_l1)
    # cannot catch open file handle
    assert delta == 0

    # now the file handle get opened when we run through
    # the generator
    list(data)
    open_files_l3 = proc.open_files()
    delta = len(open_files_l3) - len(open_files_l1)
    # cannot catch open file handle
    assert delta == 0

    # free the fish
    pe.free_resources()
    open_files_l4 = proc.open_files()
    # this confirms that no more open file handle
    assert open_files_l1 == open_files_l4


def test_issue_23():
    if not IN_TRAVIS:
        pytest.skip()
    pe.get_book(
        url="https://github.com/pyexcel/pyexcel-ods/raw/master/tests/fixtures/white_space.ods",
        library="pyexcel-odsr",
    )
    # flake8: noqa


def get_fixtures(filename):
    return os.path.join("tests", "fixtures", filename)


def test_multiline_sheet_and_row_boundaries():
    from pyexcel_odsr.messyods import ODSTableSet

    content = b"""<office:document-content
        xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
        xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0">
      <office:body><office:spreadsheet>
        <table:table table:name="First">
          <table:table-row>
            <table:table-cell office:value-type="float" office:value="42"/>
          </table:table-row>
        </table:table>
        <table:table table:name="Second">
          <table:table-row><table:table-cell/></table:table-row>
        </table:table>
      </office:spreadsheet></office:body>
    </office:document-content>"""
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        archive.writestr("content.xml", content)
    stream.seek(0)
    sheets = ODSTableSet(stream).make_tables()
    assert [sheet.name for sheet in sheets] == ["First", "Second"]
    assert list(sheets[0].raw()) == [[("42", "float")]]
    assert list(sheets[1].raw()) == [[("", "string")]]
