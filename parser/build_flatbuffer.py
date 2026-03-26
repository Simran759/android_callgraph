import json
import flatbuffers

from CallGraph import Graph
from CallGraph import Directory
from CallGraph import File
from CallGraph import Function


with open("callgraph_with_files.json") as f:
    data = json.load(f)

# build directory structure
structure = {}

for func in data:

    file_path = func["file"]
    if not file_path:
        continue

    parts = file_path.split("/")
    directory = "/".join(parts[:-1])
    file_name = parts[-1]

    if directory not in structure:
        structure[directory] = {}

    if file_name not in structure[directory]:
        structure[directory][file_name] = []

    structure[directory][file_name].append(func)


builder = flatbuffers.Builder(1024)

directory_offsets = []

for directory, files in structure.items():

    file_offsets = []

    for file_name, functions in files.items():

        func_offsets = []

        for func in functions:

            name = builder.CreateString(func["name"])
            file_str = builder.CreateString(file_name)

            # calls
            call_strings = [builder.CreateString(c) for c in func["calls"]]

            Function.FunctionStartCallsVector(builder,len(call_strings))
            for c in reversed(call_strings):
                builder.PrependUOffsetTRelative(c)
            calls_vec = builder.EndVector()

            # callers
            caller_strings = [builder.CreateString(c) for c in func["called_by"]]

            Function.FunctionStartCalledByVector(builder,len(caller_strings))
            for c in reversed(caller_strings):
                builder.PrependUOffsetTRelative(c)
            callers_vec = builder.EndVector()

            Function.FunctionStart(builder)
            Function.FunctionAddName(builder,name)
            Function.FunctionAddFile(builder,file_str)
            Function.FunctionAddCalls(builder,calls_vec)
            Function.FunctionAddCalledBy(builder,callers_vec)

            func_offset = Function.FunctionEnd(builder)

            func_offsets.append(func_offset)

        File.FileStartFunctionsVector(builder,len(func_offsets))
        for f in reversed(func_offsets):
            builder.PrependUOffsetTRelative(f)
        funcs_vec = builder.EndVector()

        file_name_str = builder.CreateString(file_name)

        File.FileStart(builder)
        File.FileAddName(builder,file_name_str)
        File.FileAddFunctions(builder,funcs_vec)

        file_offset = File.FileEnd(builder)

        file_offsets.append(file_offset)

    FileVectorStart = Directory.DirectoryStartFilesVector
    FileVectorStart(builder,len(file_offsets))

    for f in reversed(file_offsets):
        builder.PrependUOffsetTRelative(f)

    files_vec = builder.EndVector()

    dir_str = builder.CreateString(directory)

    Directory.DirectoryStart(builder)
    Directory.DirectoryAddPath(builder,dir_str)
    Directory.DirectoryAddFiles(builder,files_vec)

    dir_offset = Directory.DirectoryEnd(builder)

    directory_offsets.append(dir_offset)


Graph.GraphStartDirectoriesVector(builder,len(directory_offsets))
for d in reversed(directory_offsets):
    builder.PrependUOffsetTRelative(d)

dirs_vec = builder.EndVector()

Graph.GraphStart(builder)
Graph.GraphAddDirectories(builder,dirs_vec)

graph = Graph.GraphEnd(builder)

builder.Finish(graph)

buf = builder.Output()

with open("callgraph_db.bin","wb") as f:
    f.write(buf)

print("FlatBuffer database created: callgraph_db.bin")
