// Runtime for the generated C++ drivers. You never need to edit this.
// Wire format is documented in runtime/rust/neet_rt.rs.
#pragma once
#include "neet_prelude.hpp"

namespace neet {

constexpr size_t MAX_NODES = 2'000'000;

struct Reader {
    vector<string> toks;
    size_t pos = 0;
    Reader() {
        string t;
        while (cin >> t) toks.push_back(std::move(t));
    }
    const string& tok() { return toks.at(pos++); }
    size_t len() { return stoul(tok()); }
    int readInt() { return stoi(tok()); }
    long long readLong() { return stoll(tok()); }
    double readDouble() { return stod(tok()); }
    bool readBool() { return tok() == "1"; }
    char readChar() { return static_cast<char>(stoi(tok())); }
    string readString() {
        const string& t = tok();
        string s;
        for (size_t i = 1; i + 1 < t.size(); i += 2) s.push_back(static_cast<char>(stoi(t.substr(i, 2), nullptr, 16)));
        return s;
    }
    optional<int> readOptInt() {
        const string& t = tok();
        if (t == "#") return nullopt;
        return stoi(t);
    }
    ListNode* readListNode() {
        size_t n = len();
        vector<int> v(n);
        for (auto& x : v) x = readInt();
        ListNode* head = nullptr;
        for (size_t i = n; i-- > 0;) head = new ListNode(v[i], head);
        return head;
    }
    // 141: values, then pos; the tail links back to node pos (-1: no cycle).
    ListNode* readCycleList() {
        size_t n = len();
        vector<ListNode*> nodes(n);
        for (auto& x : nodes) x = new ListNode(readInt());
        for (size_t i = 0; i + 1 < n; i++) nodes[i]->next = nodes[i + 1];
        int pos = readInt();
        if (n && pos >= 0) nodes[n - 1]->next = nodes[pos];
        return n ? nodes[0] : nullptr;
    }
    TreeNode* readTreeNode() {
        size_t n = len();
        vector<optional<int>> v(n);
        for (auto& x : v) x = readOptInt();
        if (n == 0 || !v[0]) return nullptr;
        TreeNode* root = new TreeNode(*v[0]);
        deque<TreeNode*> q{root};
        size_t i = 1;
        while (i < n) {
            TreeNode* node = q.front();
            q.pop_front();
            if (v[i]) { node->left = new TreeNode(*v[i]); q.push_back(node->left); }
            if (++i < n) {
                if (v[i]) { node->right = new TreeNode(*v[i]); q.push_back(node->right); }
                ++i;
            }
        }
        return root;
    }
};

struct Writer {
    string buf;
    void push(const string& t) { buf += ' '; buf += t; }
    void beginCase() { buf += "\n@@NEET@@ OK"; }
    void endCase(long long ns) {
        buf += " @" + to_string(ns) + '\n';
        cout << buf << flush;  // per case, so a crash still names the case
        buf.clear();
    }
    void writeLen(size_t n) { push(to_string(n)); }
    void writeNull() { push("#"); }
    void writeInt(int v) { push(to_string(v)); }
    void writeLong(long long v) { push(to_string(v)); }
    void writeDouble(double v) {
        char b[64];
        snprintf(b, sizeof b, "%.17g", v);
        push(b);
    }
    void writeBool(bool v) { push(v ? "1" : "0"); }
    void writeChar(char v) { push(to_string(static_cast<unsigned char>(v))); }
    void writeString(const string& v) {
        static const char* hx = "0123456789abcdef";
        string t = "s";
        for (unsigned char c : v) { t += hx[c >> 4]; t += hx[c & 15]; }
        push(t);
    }
    void writeListNode(ListNode* head) {
        vector<int> v;
        for (auto* c = head; c; c = c->next) {
            v.push_back(c->val);
            if (v.size() > MAX_NODES) throw runtime_error("linked list too long: is there a cycle?");
        }
        writeLen(v.size());
        for (int x : v) writeInt(x);
    }
    void writeTreeNode(TreeNode* root) {
        vector<optional<int>> out;
        deque<TreeNode*> q{root};
        while (!q.empty()) {
            TreeNode* n = q.front();
            q.pop_front();
            if (!n) { out.push_back(nullopt); continue; }
            out.push_back(n->val);
            if (out.size() > MAX_NODES) throw runtime_error("tree too big: is there a cycle?");
            q.push_back(n->left);
            q.push_back(n->right);
        }
        while (!out.empty() && !out.back()) out.pop_back();
        writeLen(out.size());
        for (auto& x : out) { if (x) writeInt(*x); else writeNull(); }
    }
};

inline long long nowNs() {
    return chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now().time_since_epoch()).count();
}

}  // namespace neet
