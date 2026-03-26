import os
import json
from lxml import etree

xml_dir = "../analysis/output/android13/xml"

functions = []

for file in os.listdir(xml_dir):

    if not file.endswith(".xml"):
        continue

    path = os.path.join(xml_dir, file)

    try:
        parser = etree.XMLParser(recover=True)
        tree = etree.parse(path, parser)
        root = tree.getroot()
    except:
        continue

    for member in root.xpath("//memberdef[@kind='function']"):

        name_node = member.find("name")
        if name_node is None:
            continue

        name = name_node.text

        location = member.find("location")
        file_path = None

        if location is not None:
            file_path = location.get("file")

        calls = []
        callers = []

        for ref in member.findall("references"):
            if ref.text:
                calls.append(ref.text)

        for ref in member.findall("referencedby"):
            if ref.text:
                callers.append(ref.text)

        functions.append({
            "name": name,
            "file": file_path,
            "calls": calls,
            "called_by": callers
        })

print("Functions extracted:", len(functions))

with open("callgraph_with_files.json","w") as f:
    json.dump(functions,f,indent=2)
