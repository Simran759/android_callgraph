import CallGraph.Graph as Graph

with open("callgraph.bin", "rb") as f:
    buf = f.read()

graph = Graph.Graph.GetRootAsGraph(buf, 0)

print("Total functions:", graph.FunctionsLength())

func = graph.Functions(0)

print("Function:", func.Name())

for i in range(func.CallsLength()):
    print("calls ->", func.Calls(i))
