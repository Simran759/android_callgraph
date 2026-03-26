# from flask import Flask, jsonify
# from graphviz import Digraph
# from flask_cors import CORS
# from graph_loader import GraphLoader

# app = Flask(__name__)
# CORS(app)
# graphdb = GraphLoader("parser/callgraph_db.bin")


# @app.route("/directories")
# def directories():

#     return jsonify(graphdb.get_directories())

# @app.route("/directory-tree")
# def directory_tree():
#     return jsonify(graphdb.build_tree())
# @app.route("/files/<path:directory>")
# def files(directory):

#     return jsonify(graphdb.get_files(directory))


# @app.route("/functions/<path:directory>/<file>")
# def functions(directory, file):

#     return jsonify(graphdb.get_functions(directory, file))
# @app.route("/function/<name>")
# def function_info(name):

#     func = graphdb.get_function(name)

#     if not func:
#         return jsonify({"error":"not found"})

#     calls = [func.Calls(i).decode() for i in range(func.CallsLength())]
#     callers = [func.CalledBy(i).decode() for i in range(func.CalledByLength())]

#     return jsonify({
#         "name": name,
#         "calls": calls,
#         "callers": callers
#     })
# @app.route("/browse", defaults={"path": ""})
# @app.route("/browse/<path:path>")
# def browse(path):

#     dirs=set()
#     files=set()

#     for i in range(graphdb.graph.DirectoriesLength()):

#         full=graphdb.graph.Directories(i).Path().decode()

#         parts=full.split("/")

#         if path=="":
#             dirs.add(parts[0])
#         else:

#             if not full.startswith(path):
#                 continue

#             rest=full[len(path):].strip("/")

#             if "/" in rest:
#                 dirs.add(rest.split("/")[0])
#             elif rest!="":
#                 dirs.add(rest)

#     return jsonify({
#         "directories":sorted(list(dirs)),
#         "files":sorted(list(files))
#     })
# @app.route("/graph/<name>")
# def graph(name):

#     func = graphdb.get_function(name)

#     if not func:
#         return "Function not found"

#     dot = Digraph(format="svg")

#     center = name
#     dot.node(center)

#     for i in range(func.CallsLength()):
#         callee = func.Calls(i).decode()
#         dot.edge(center, callee)

#     for i in range(func.CalledByLength()):
#         caller = func.CalledBy(i).decode()
#         dot.edge(caller, center)

#     return dot.pipe(format="svg")

# @app.route("/source/<path:file>")
# def source(file):

#     path=os.path.join(AOSP_ROOT,file)

#     with open(path) as f:
#         return jsonify({
#             "code":f.read()
#         })
# def reachability(start, depth):

#     visited = set()
#     queue = [(start, 0)]
#     edges = []

#     while queue:

#         node, d = queue.pop(0)

#         if d >= depth:
#             continue

#         func = graphdb.get_function(node)

#         if not func:
#             continue

#         for i in range(func.CallsLength()):

#             callee = func.Calls(i).decode()

#             edges.append((node, callee))

#             if callee not in visited:

#                 visited.add(callee)
#                 queue.append((callee, d + 1))

#     return edges
# @app.route("/reach/<func>/<int:depth>")
# def reach(func,depth):

#     edges=reachability(func,depth)

#     return jsonify(edges)
# if __name__ == "__main__":

#     app.run(debug=True, port=5000)
from importlib.resources import path
import re

from flask import Flask, jsonify
from flask_cors import CORS
import os

from graph_matrix import MatrixGraph
from reachability import reach

app = Flask(__name__)
CORS(app)

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

AOSP = {
    "13": os.path.join(BASE, "analysis/source/android13"),
    "14": os.path.join(BASE, "analysis/source/android14")
}
# call graph
graph = MatrixGraph("../parser/callgraph_matrix.bin")


# -------------------------
# LIST DIRECTORIES
# -------------------------

@app.route("/dirs/<version>")
def dirs(version):

    root = AOSP.get(version)

    print("Directory root:", root)

    if not root or not os.path.exists(root):
        return jsonify(["PATH ERROR"])

    items = []

    for name in os.listdir(root):

        if os.path.isdir(os.path.join(root,name)):
            items.append(name)

    return jsonify(sorted(items))


# -------------------------
# LIST FILES IN DIRECTORY
# -------------------------

@app.route("/files/<version>/<path:dirpath>")
def files(version, dirpath):

    root = AOSP.get(version)

    if not root:
        return jsonify({"dirs": [], "files": []})

    path = os.path.join(root, dirpath)

    if not os.path.exists(path):
        return jsonify({"dirs": [], "files": []})

    dirs = []
    files = []

    for name in os.listdir(path):

        full = os.path.join(path, name)

        if os.path.isdir(full):
            dirs.append(name)

        elif name.endswith((".java", ".cpp", ".c", ".h")):
            files.append(name)

    return jsonify({
        "dirs": sorted(dirs),
        "files": sorted(files)
    })


# -------------------------
# LIST FUNCTIONS IN FILE
# -------------------------

@app.route("/functions/<version>/<path:dirpath>/<file>")
def functions(version,dirpath,file):

    path = os.path.join(AOSP[version],dirpath,file)

    if not os.path.exists(path):
        return jsonify([])
    funcs = []
    import re

    pattern = re.compile(r'\b([A-Za-z_][A-Za-z0-9_]*)\s*\(')

    keywords = {
    "if","for","while","switch","catch","return",
    "sizeof","new","delete"
    }

    with  open(path,"r",errors="ignore") as f:

        for line in f:

            line = line.strip()

        # must look like function definition
            if "(" not in line or ")" not in line:
                continue

            if line.startswith("//") or line.startswith("*"):
                continue

            match = pattern.search(line)

            if not match:
                continue

            name = match.group(1)

            if name in keywords:
                continue

            funcs.append(name)
    funcs = list(dict.fromkeys(funcs))
    return jsonify(funcs[:200])


# -------------------------
# SOURCE CODE VIEWER
# -------------------------

@app.route("/source/<path:file>")
def source(file):

    for root in AOSP.values():

        path = os.path.join(root,file)

        if os.path.exists(path):

            with open(path,"r",errors="ignore") as f:
                return jsonify({"code":f.read()})

    return jsonify({"code":"file not found"})


# -------------------------
# CALL GRAPH REACHABILITY
# -------------------------

@app.route("/reach/<func>/<int:depth>")
def reach_api(func,depth):

    edges = reach(graph,func,depth)

    return jsonify(edges)


# -------------------------
# RUN SERVER
# -------------------------

if __name__ == "__main__":

    print("Android Call Graph Backend Running")

    app.run(port=5000,debug=True)