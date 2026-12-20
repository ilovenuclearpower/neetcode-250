"""Brute force: the obviously correct version. Slow is fine, built-ins are fine.

The grader uses this as the answer key for thousands of random tests,
so make it simple enough that you trust it."""


from typing import List, Optional, Dict, Set


class Solution:
    def safeServices(self, n: int, calls: List[List[int]]) -> List[int]:
        graph = {}
        good = set()
        for i in range(n):
            good.add(i)
        for i in range(n):
            graph[i] = []
        for i in range(len(calls)):
            graph[i].extend(calls[i])
        print(graph)
        seen = set()
        bad = set()
        for i in range(n):
            self.dfs(i, graph, seen, {}, bad)
        print(bad, good.difference(bad))
        return list(good.difference(bad))
    def dfs(self, node: int, graph: Dict[int, List[int]], seen: Set[int], path: Dict[int,int], bad: Set[int]):
        if node in seen:
            if node in path or node in bad:
                bad.update(list(path.keys()))
            return None
        seen.add(node)
        path[node] = len(path)
        for child in graph[node]:
            self.dfs(child, graph, seen, path, bad)
        del path[node]
        return None


