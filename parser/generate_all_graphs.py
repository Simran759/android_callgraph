import os
import re
from graphviz import Digraph
import CallGraph.Graph as Graph

# load flatbuffer
with open("callgraph.bin", "rb") as f:
    buf = f.read()

graph = Graph.Graph.GetRootAsGraph(buf, 0)

output_dir = "../graphs"
os.makedirs(output_dir, exist_ok=True)

total = graph.FunctionsLength()

print("Total functions:", total)

def safe_id(name):
    # remove characters Graphviz dislikes
    return re.sub(r'[^a-zA-Z0-9_]', '_', name)

for i in range(total):

    func = graph.Functions(i)
    name = func.Name().decode()

    dot = Digraph(format="svg")

    center_id = safe_id(name)
    dot.node(center_id, label=name)

    # callees
    for j in range(func.CallsLength()):
        callee = func.Calls(j).decode()
        callee_id = safe_id(callee)

        dot.node(callee_id, label=callee)
        dot.edge(center_id, callee_id)

    # callers
    for j in range(func.CalledByLength()):
        caller = func.CalledBy(j).decode()
        caller_id = safe_id(caller)

        dot.node(caller_id, label=caller)
        dot.edge(caller_id, center_id)

    file_name = safe_id(name)

    dot.render(
        os.path.join(output_dir, file_name),
        cleanup=True
    )

    if i % 100 == 0:
        print("Generated:", i, "/", total)

print("All graphs generated.")