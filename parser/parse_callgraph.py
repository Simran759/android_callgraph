import os
import json
from lxml import etree

xml_dir = "../analysis/output/android13/xml"

call_graph = {}

files_processed = 0
files_skipped = 0

for file in os.listdir(xml_dir):

    if not file.endswith(".xml"):
        continue

    path = os.path.join(xml_dir, file)

    try:
        parser = etree.XMLParser(recover=True)
        tree = etree.parse(path, parser)
        root = tree.getroot()

    except Exception as e:
        files_skipped += 1
        print("Skipped:", file)
        continue

    files_processed += 1

    for member in root.xpath("//memberdef[@kind='function']"):

        name_node = member.find("name")

        if name_node is None:
            continue

        name = name_node.text

        callees = []
        callers = []

        for ref in member.findall("references"):
            if ref.text:
                callees.append(ref.text)

        for ref in member.findall("referencedby"):
            if ref.text:
                callers.append(ref.text)

        call_graph[name] = {
            "calls": callees,
            "called_by": callers
        }

print("Processed files:", files_processed)
print("Skipped files:", files_skipped)
print("Total functions:", len(call_graph))

with open("callgraph.json", "w") as f:
    json.dump(call_graph, f, indent=2)