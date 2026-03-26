import CallGraph.Graph as Graph

class GraphLoader:

    def __init__(self, path):

        with open(path, "rb") as f:
            buf = f.read()

        self.graph = Graph.Graph.GetRootAsGraph(buf, 0)

    def get_directories(self):

        dirs = []

        for i in range(self.graph.DirectoriesLength()):
            d = self.graph.Directories(i)
            dirs.append(d.Path().decode())

        return dirs


    def get_files(self, directory):

        for i in range(self.graph.DirectoriesLength()):

            d = self.graph.Directories(i)

            if d.Path().decode() == directory:

                files = []

                for j in range(d.FilesLength()):
                    files.append(d.Files(j).Name().decode())

                return files

        return []


    def get_functions(self, directory, file):

        for i in range(self.graph.DirectoriesLength()):

            d = self.graph.Directories(i)

            if d.Path().decode() != directory:
                continue

            for j in range(d.FilesLength()):

                f = d.Files(j)

                if f.Name().decode() != file:
                    continue

                funcs = []

                for k in range(f.FunctionsLength()):
                    funcs.append(f.Functions(k).Name().decode())

                return funcs

        return []


    def get_function(self, name):

        for i in range(self.graph.DirectoriesLength()):

            d = self.graph.Directories(i)

            for j in range(d.FilesLength()):

                f = d.Files(j)

                for k in range(f.FunctionsLength()):

                    func = f.Functions(k)

                    if func.Name().decode() == name:
                        return func

        return None
    
    def build_tree(self):

        tree = {}

        for i in range(self.graph.DirectoriesLength()):

            path = self.graph.Directories(i).Path().decode()

            parts = path.split("/")

            node = tree

            for p in parts:

                if p not in node:
                    node[p] = {}

                node = node[p]

        return tree