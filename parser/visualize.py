import json
from graphviz import Digraph

with open("callgraph.json") as f:
    graph = json.load(f)

function = "startProcessLocked"

dot = Digraph()

for callee in graph[function]["calls"]:
    dot.edge(function, callee)

for caller in graph[function]["called_by"]:
    dot.edge(caller, function)

dot.render("function_graph", format="png")