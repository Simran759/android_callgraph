def reach(graph,start_name,depth):
    MAX_EDGES = 200
    start = graph.get_index(start_name)

    if start is None:
        return []

    visited=set()
    queue=[(start,0)]

    edges=[]

    while queue:

        node,d = queue.pop(0)

        if d>=depth:
            continue

        for nxt in graph.neighbors(node):

            edges.append((graph.get_name(node),
                          graph.get_name(nxt)))

            if nxt not in visited:

                visited.add(nxt)
                queue.append((nxt,d+1))
            if len(edges) > MAX_EDGES:
                break

    return edges    
