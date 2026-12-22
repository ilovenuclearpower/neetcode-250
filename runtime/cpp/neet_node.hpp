#pragma once
// LeetCode 138's Node, unchanged. Only problems that use it include this,
// so everywhere else you can name your own struct Node.
class Node {
public:
    int val;
    Node* next;
    Node* random;

    Node(int _val) {
        val = _val;
        next = nullptr;
        random = nullptr;
    }
};
