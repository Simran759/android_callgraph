import os
import json
from lxml import etree

XML_DIR = "../analysis/output/android13/xml"

functions = []

for file in os.listdir(XML_DIR):

    if not file.endswith(".xml"):
        continue

    path = os.path.join(XML_DIR, file)

    try:
        tree = etree.parse(path)
    except:
        continue

    root = tree.getroot()

    for member in root.xpath("//memberdef[@kind='function']"):

        name_node = member.find("name")
        if name_node is None:
            continue

        name = name_node.text

        calls = []

        for ref in member.findall("references"):
            if ref.text:
                calls.append(ref.text)

        functions.append({
            "name": name,
            "calls": calls
        })

print("Functions:", len(functions))

with open("functions.json","w") as f:
    json.dump(functions,f)