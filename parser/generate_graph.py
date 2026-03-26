import CallGraph.Graph as Graph
from graphviz import Digraph

# load flatbuffer
with open("callgraph.bin","rb") as f:
    buf = f.read()

graph = Graph.Graph.GetRootAsGraph(buf,0)

# function to visualize
target_function = "startProcessLocked"

dot = Digraph()

for i in range(graph.FunctionsLength()):

    func = graph.Functions(i)

    name = func.Name().decode()

    if name == target_function:

        # add center node
        dot.node(name)

        # callees
        for j in range(func.CallsLength()):
            callee = func.Calls(j).decode()
            dot.node(callee)
            dot.edge(name, callee)

        # callers
        for j in range(func.CalledByLength()):
            caller = func.CalledBy(j).decode()
            dot.node(caller)
            dot.edge(caller, name)

        break

dot.render("function_graph",format="svg",cleanup=True)

print("Graph generated: function_graph.svg")
