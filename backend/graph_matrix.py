from CallGraph import Graph

class MatrixGraph:

    def __init__(self, path):

        with open(path,"rb") as f:
            buf = f.read()

        self.graph = Graph.Graph.GetRootAsGraph(buf,0)

        self.node_count = self.graph.NodesLength()

    def get_name(self,index):

        return self.graph.Nodes(index).Name().decode()

    def get_index(self,name):

        for i in range(self.node_count):

            if self.get_name(i) == name:
                return i

        return None

    def neighbors(self,index):

        row = self.graph.Edges(index)

        for i in range(row.TargetsLength()):
            yield row.Targets(i)