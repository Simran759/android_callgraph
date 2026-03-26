import json
import flatbuffers

from CallGraph import Graph
from CallGraph import Function


with open("callgraph.json") as f:
    data = json.load(f)

builder = flatbuffers.Builder(1024)

function_offsets = []

for fname, details in data.items():

    name = builder.CreateString(fname)

    calls = []
    for c in details["calls"]:
        calls.append(builder.CreateString(c))

    Function.FunctionStartCallsVector(builder, len(calls))
    for c in reversed(calls):
        builder.PrependUOffsetTRelative(c)
    calls_vec = builder.EndVector()

    called = []
    for c in details["called_by"]:
        called.append(builder.CreateString(c))

    Function.FunctionStartCalledByVector(builder, len(called))
    for c in reversed(called):
        builder.PrependUOffsetTRelative(c)
    called_vec = builder.EndVector()

    Function.FunctionStart(builder)
    Function.FunctionAddName(builder, name)
    Function.FunctionAddCalls(builder, calls_vec)
    Function.FunctionAddCalledBy(builder, called_vec)

    func = Function.FunctionEnd(builder)

    function_offsets.append(func)


Graph.GraphStartFunctionsVector(builder, len(function_offsets))
for f in reversed(function_offsets):
    builder.PrependUOffsetTRelative(f)

functions_vector = builder.EndVector()

Graph.GraphStart(builder)
Graph.GraphAddFunctions(builder, functions_vector)

graph = Graph.GraphEnd(builder)

builder.Finish(graph)

buf = builder.Output()

with open("callgraph.bin", "wb") as f:
    f.write(buf)

print("FlatBuffer file created: callgraph.bin")
