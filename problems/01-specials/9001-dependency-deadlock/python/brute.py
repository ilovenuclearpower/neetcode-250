"""Brute force: the obviously correct version. Slow is fine, built-ins are fine.

The grader uses this as the answer key for thousands of random tests,
so make it simple enough that you trust it."""

from typing import List, Optional, Dict
from collections import deque


class Solution:
    def findCycle(self, n: int, edges: List[List[int]]) -> List[int]:
        ## first we find all the connected components.
        graph = {}
        for source, target in edges:
            if not graph[source]:
                graph[source] = [target]
            else:
                graph[source].append(target)
            if not graph[target]:
                graph[target] = [source]
            else:
                graph[source].append(target)
        print(graph)
        return self.dfs(0, graph, [])


    def dfs(self, node: int, graph: Dict[int, List[int]], path: List[int]):
        start = node
        seen = set()
        if node in seen:
            return path
        else:
            seen.add(node)
            path.append(node)
            for child in graph[node]:
                self.dfs(child, graph, path)
            path.pop()
        return []

            

 
        raise NotImplementedError("neet: replace me")
