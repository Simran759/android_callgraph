import json
import os

with open("callgraph_with_files.json") as f:
    data = json.load(f)

index = {}

for func in data:

    file = func["file"]
    if not file:
        continue

    directory = os.path.dirname(file)

    if directory not in index:
        index[directory] = {}

    if file not in index[directory]:
        index[directory][file] = []

    index[directory][file].append(func["name"])

with open("directory_index.json","w") as f:
    json.dump(index,f,indent=2)

print("Directory index created")
