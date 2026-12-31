from io import BytesIO
from zipfile import ZipFile

import pytest

from pyexcel_odsr.odsr import ODSBook, FODSBook


@pytest.mark.parametrize("flat", [False, True])
def test_covered_cells_keep_following_values_in_their_columns(flat):
    root = "document" if flat else "document-content"
    xml = (
        '<office:{0} xmlns:office="urn:oasis:names:tc:opendocument:'
        'xmlns:office:1.0" xmlns:table="urn:oasis:names:tc:opendocument:'
        'xmlns:table:1.0"><office:body><office:spreadsheet>'
        '<table:table table:name="Sales"><table:table-row>'
        '<table:table-cell table:number-columns-spanned="3" '
        'office:value-type="float" office:value="10"/>'
        '<table:covered-table-cell table:number-columns-repeated="2"/>'
        '<table:table-cell office:value-type="float" office:value="42"/>'
        "</table:table-row></table:table></office:spreadsheet>"
        "</office:body></office:{0}>"
    ).format(root).encode()
    if flat:
        reader = FODSBook(BytesIO(xml), "fods")
    else:
        data = BytesIO()
        with ZipFile(data, "w") as archive:
            archive.writestr("content.xml", xml)
        data.seek(0)
        reader = ODSBook(data, "ods")
    sheet = reader.read_sheet(0)
    row = next(sheet.row_iterator())
    assert list(sheet.column_iterator(row)) == [10, "", "", 42]
