import xml.etree.ElementTree as ET
import json
import sys


def tag_name(element):
    """Return XML tag without its namespace."""
    return element.tag.split("}")[-1]


def find_child(element, name):
    return next(
        (child for child in element if tag_name(child) == name),
        None
    )


def parse_iodd(xml_path):
    root = ET.parse(xml_path).getroot()

    # Resolve all translated text IDs.
    texts = {}
    for element in root.iter():
        if tag_name(element) == "Text":
            texts[element.get("id")] = element.get("value")

    result = {
        "device": "TwoGrip TG-200",
        "process_data": {},
        "parameters": {}
    }

    # Parse process data dynamically.
    for direction in ("ProcessDataIn", "ProcessDataOut"):
        section = next(
            (e for e in root.iter() if tag_name(e) == direction),
            None
        )

        if section is None:
            raise ValueError(f"Missing {direction} in IODD")

        signals = {}

        for item in section.iter():
            if tag_name(item) != "RecordItem":
                continue

            name_element = find_child(item, "Name")
            text_id = (
                name_element.get("textId")
                if name_element is not None else None
            )
            name = texts.get(text_id, text_id)

            signals[name] = {
                "subindex": int(item.get("subindex")),
                "bit_offset": int(item.get("bitOffset"))
            }

        result["process_data"][direction] = {
            "id": section.get("id"),
            "bit_length": int(section.get("bitLength")),
            "signals": signals
        }

    # Parse custom acyclic parameters.
    xsi_type = "{http://www.w3.org/2001/XMLSchema-instance}type"

    for variable in root.iter():
        if tag_name(variable) != "Variable":
            continue

        datatype = find_child(variable, "Datatype")
        name_element = find_child(variable, "Name")

        text_id = (
            name_element.get("textId")
            if name_element is not None else None
        )
        name = texts.get(text_id, variable.get("id"))

        result["parameters"][name] = {
            "index": int(variable.get("index")),
            "access": variable.get("accessRights"),
            "default": variable.get("defaultValue"),
            "data_type": (
                datatype.get(xsi_type)
                if datatype is not None else None
            ),
            "bit_length": (
                int(datatype.get("bitLength"))
                if datatype is not None
                and datatype.get("bitLength")
                else None
            )
        }

    return result


if __name__ == "__main__":
    xml_path = (
        sys.argv[1]
        if len(sys.argv) > 1
        else "iodd/TwoGrip-TG200-IODD1.1.xml"
    )

    data = parse_iodd(xml_path)

    print("\n========== IODD PARSER RESULT ==========\n")
    print(json.dumps(data, indent=4))
    print("\n========== PARSING SUCCESSFUL ==========\n")
