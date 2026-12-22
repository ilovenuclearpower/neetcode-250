import java.util.*;

class Solution {
    public int[] safeServices(int n, int[][] calls) {
    HashSet<Integer> bad = new HashSet<Integer>();
    HashSet<Integer> good = new HashSet<Integer>();
    HashSet<Integer> seen = new HashSet<Integer>();
    for (int i = 0; i < n; i++) {
      good.add(i);
    }
    for (int i = 0; i < n; i++ ) {
      HashSet<Integer> path = new HashSet<Integer>();
      dfs(i, calls, path, seen, bad);
    }
    good.removeAll(bad);
    return good.stream().mapToInt(Integer::intValue).sorted().toArray();

};
    public void dfs(int node, int[][] graph, HashSet<Integer> path, HashSet<Integer> seen, HashSet<Integer> bad) {
      if (seen.contains(node)) {
        if (bad.contains(node) || path.contains(node)) {
          bad.addAll(path);
          return;
    };
      return;
    };
      seen.add(node);
      path.add(node);
      for (int child: graph[node]){
        dfs(child, graph, path, seen, bad);
    }
      path.remove(node);

}
}

