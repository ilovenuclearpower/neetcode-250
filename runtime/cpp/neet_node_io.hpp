#pragma once
// Wire format for 138's Node lists: n, then (val, random index or #) per node.
// The driver poisons the input nodes before reading your copy back, so a
// "copy" that reuses an original node can't pass.
#include "neet_io.hpp"
#include "neet_node.hpp"
#include <unordered_map>

namespace neet {
inline vector<Node*>& randomInputs() { static vector<Node*> v; return v; }

inline Node* readRandomList(Reader& r) {
    size_t n = r.len();
    vector<Node*> a(n);
    vector<optional<int>> rnd(n);
    for (size_t i = 0; i < n; i++) { a[i] = new Node(r.readInt()); rnd[i] = r.readOptInt(); }
    for (size_t i = 0; i < n; i++) {
        if (i + 1 < n) a[i]->next = a[i + 1];
        a[i]->random = rnd[i] ? a[*rnd[i]] : nullptr;
        randomInputs().push_back(a[i]);
    }
    return n ? a[0] : nullptr;
}

inline void writeRandomList(Writer& w, Node* head) {
    for (Node* x : randomInputs()) x->val = -1000000007;
    randomInputs().clear();
    unordered_map<Node*, int> idx;
    vector<Node*> order;
    for (Node* c = head; c; c = c->next) {
        if (idx.count(c)) throw runtime_error("your copied list has a cycle through next");
        idx[c] = order.size();
        order.push_back(c);
    }
    w.writeLen(order.size());
    for (Node* c : order) {
        w.writeInt(c->val);
        if (!c->random) { w.writeNull(); continue; }
        auto it = idx.find(c->random);
        if (it == idx.end()) throw runtime_error("a random pointer points outside your copied list");
        w.writeInt(it->second);
    }
}
}  // namespace neet
