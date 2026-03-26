import json
import flatbuffers

from CallGraph import Graph
from CallGraph import Node
from CallGraph import EdgeRow


with open("functions.json") as f:
    data = json.load(f)

function_index = {}
index_function = []

# build node index

for func in data:

    name = func["name"]

    if name not in function_index:

        function_index[name] = len(index_function)
        index_function.append(name)

# build adjacency list

edges = [[] for _ in range(len(index_function))]

for func in data:

    src = function_index[func["name"]]

    for callee in func["calls"]:

        if callee not in function_index:

            function_index[callee] = len(index_function)
            index_function.append(callee)
            edges.append([])

        dst = function_index[callee]

        edges[src].append(dst)


builder = flatbuffers.Builder(1024)

# build nodes

node_offsets = []

for name in index_function:

    name_offset = builder.CreateString(name)

    Node.NodeStart(builder)
    Node.NodeAddName(builder, name_offset)

    node_offsets.append(Node.NodeEnd(builder))

# build edges

edge_offsets = []

for row in edges:

    EdgeRow.EdgeRowStartTargetsVector(builder, len(row))

    for v in reversed(row):
        builder.PrependInt32(v)

    targets = builder.EndVector()

    EdgeRow.EdgeRowStart(builder)
    EdgeRow.EdgeRowAddTargets(builder, targets)

    edge_offsets.append(EdgeRow.EdgeRowEnd(builder))

# nodes vector

Graph.GraphStartNodesVector(builder, len(node_offsets))

for n in reversed(node_offsets):
    builder.PrependUOffsetTRelative(n)

nodes_vec = builder.EndVector()

# edges vector

Graph.GraphStartEdgesVector(builder, len(edge_offsets))

for e in reversed(edge_offsets):
    builder.PrependUOffsetTRelative(e)

edges_vec = builder.EndVector()

# final graph

Graph.GraphStart(builder)
Graph.GraphAddNodes(builder, nodes_vec)
Graph.GraphAddEdges(builder, edges_vec)

graph = Graph.GraphEnd(builder)

builder.Finish(graph)

buf = builder.Output()

with open("callgraph_matrix.bin","wb") as f:
    f.write(buf)

print("FlatBuffer graph created")