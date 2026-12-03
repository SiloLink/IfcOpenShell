# This file was generated with the assistance of an AI coding tool.
"""Blank FILE_SCHEMA names refer to no schema, so they do not decide the file's schema."""

import pytest

import ifcopenshell

PROJECT = "#1=IFCPROJECT('0YvctVUKr0kugbFTf53O9L',$,'P',$,$,$,$,$,$);"


def spf(identifiers: str) -> str:
    return (
        "ISO-10303-21;HEADER;FILE_DESCRIPTION((''),'2;1');FILE_NAME('','',(),(),'','','');"
        f"FILE_SCHEMA(({identifiers}));ENDSEC;DATA;{PROJECT}ENDSEC;END-ISO-10303-21;"
    )


BLANK_PADDED = ("'IFC4',''", "'','IFC4'", "'IFC4','  '")


@pytest.mark.parametrize("identifiers", BLANK_PADDED)
@pytest.mark.parametrize("method", ("open", "read", "lazy"))
def test_blank_names_beside_one_schema_load_that_schema(identifiers, method, tmp_path):
    text = spf(identifiers)
    path = tmp_path / "model.ifc"
    path.write_text(text)
    if method == "open":
        model = ifcopenshell.open(path)
    elif method == "read":
        model = ifcopenshell.file.from_string(text)
    else:
        model = ifcopenshell.open(path, lazy=True)
    assert model.schema_identifier == "IFC4"
    assert [project.Name for project in model.by_type("IfcProject")] == ["P"]


@pytest.mark.parametrize("identifiers", BLANK_PADDED)
def test_streamed_file_resolves_the_named_schema(identifiers):
    instances = list(ifcopenshell.stream2_from_string(spf(identifiers)))
    assert [i["type"] for i in instances if i["id"]] == ["IfcProject"]


@pytest.mark.parametrize("identifiers", BLANK_PADDED)
def test_header_keeps_the_authored_names(identifiers, tmp_path):
    path = tmp_path / "model.ifc"
    path.write_text(spf(identifiers))
    authored = tuple(name.strip("'") for name in identifiers.split(","))
    assert ifcopenshell.open(path).header.file_schema.schema_identifiers == authored


@pytest.mark.parametrize("identifiers", ("''", "'',' '", "'IFC4','IFC2X3'", "'IFC4','','IFC2X3'"))
def test_without_exactly_one_named_schema_the_file_stays_unsupported(identifiers, tmp_path):
    path = tmp_path / "model.ifc"
    path.write_text(spf(identifiers))
    with pytest.raises(ifcopenshell.SchemaError):
        ifcopenshell.open(path)
