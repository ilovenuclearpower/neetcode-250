// Runtime for the generated Rust drivers. You never need to edit this.
//
// ListNode and TreeNode match LeetCode's definitions exactly, so code you
// write against them can be pasted into LeetCode unchanged.
//
// Wire format (shared by every language): whitespace-separated tokens.
//   int/long/double  decimal text        bool  1 / 0
//   char             Unicode code point  string  "s" + UTF-8 bytes in hex
//   list/array       length, then items  null  "#"
//   ListNode         like a list of ints
//   TreeNode         level order, "#" for a missing child
//
// Each case is answered with one line: @@NEET@@ OK <value tokens> @<nanoseconds>
// The marker lets your own println! output share stdout without confusing the grader.
#![allow(dead_code)]

use std::cell::RefCell;
use std::io::{Read, Write};
use std::rc::Rc;

#[derive(PartialEq, Eq, Clone, Debug)]
pub struct ListNode {
    pub val: i32,
    pub next: Option<Box<ListNode>>,
}

impl ListNode {
    #[inline]
    pub fn new(val: i32) -> Self {
        ListNode { next: None, val }
    }
}

#[derive(Debug, PartialEq, Eq)]
pub struct TreeNode {
    pub val: i32,
    pub left: Option<Rc<RefCell<TreeNode>>>,
    pub right: Option<Rc<RefCell<TreeNode>>>,
}

impl TreeNode {
    #[inline]
    pub fn new(val: i32) -> Self {
        TreeNode { val, left: None, right: None }
    }
}

/// Stops a cyclic linked list from hanging the writer.
const MAX_NODES: usize = 2_000_000;

pub struct Reader {
    toks: Vec<String>,
    pos: usize,
}

impl Reader {
    pub fn from_stdin() -> Self {
        let mut s = String::new();
        std::io::stdin().read_to_string(&mut s).expect("read stdin");
        Reader { toks: s.split_ascii_whitespace().map(String::from).collect(), pos: 0 }
    }

    fn tok(&mut self) -> &str {
        let t = &self.toks[self.pos];
        self.pos += 1;
        t
    }

    pub fn len(&mut self) -> usize { self.tok().parse().unwrap() }
    pub fn int(&mut self) -> i32 { self.tok().parse().unwrap() }
    pub fn long(&mut self) -> i64 { self.tok().parse().unwrap() }
    pub fn double(&mut self) -> f64 { self.tok().parse().unwrap() }
    pub fn bool(&mut self) -> bool { self.tok() == "1" }
    pub fn char(&mut self) -> char { char::from_u32(self.tok().parse().unwrap()).unwrap() }

    pub fn string(&mut self) -> String {
        let t = self.tok();
        let hex = &t[1..];
        let bytes: Vec<u8> = (0..hex.len())
            .step_by(2)
            .map(|i| u8::from_str_radix(&hex[i..i + 2], 16).unwrap())
            .collect();
        String::from_utf8(bytes).unwrap()
    }

    pub fn opt_int(&mut self) -> Option<i32> {
        let t = self.tok();
        if t == "#" { None } else { Some(t.parse().unwrap()) }
    }

    pub fn list_node(&mut self) -> Option<Box<ListNode>> {
        let n = self.len();
        let vals: Vec<i32> = (0..n).map(|_| self.int()).collect();
        let mut head = None;
        for v in vals.into_iter().rev() {
            head = Some(Box::new(ListNode { val: v, next: head }));
        }
        head
    }

    pub fn tree_node(&mut self) -> Option<Rc<RefCell<TreeNode>>> {
        let n = self.len();
        let vals: Vec<Option<i32>> = (0..n).map(|_| self.opt_int()).collect();
        if vals.is_empty() || vals[0].is_none() {
            return None;
        }
        let root = Rc::new(RefCell::new(TreeNode::new(vals[0].unwrap())));
        let mut queue = std::collections::VecDeque::from([root.clone()]);
        let mut i = 1;
        while i < vals.len() {
            let node = queue.pop_front().unwrap();
            if let Some(v) = vals[i] {
                let c = Rc::new(RefCell::new(TreeNode::new(v)));
                node.borrow_mut().left = Some(c.clone());
                queue.push_back(c);
            }
            i += 1;
            if i < vals.len() {
                if let Some(v) = vals[i] {
                    let c = Rc::new(RefCell::new(TreeNode::new(v)));
                    node.borrow_mut().right = Some(c.clone());
                    queue.push_back(c);
                }
                i += 1;
            }
        }
        Some(root)
    }
}

pub struct Writer {
    buf: String,
}

impl Writer {
    pub fn new() -> Self { Writer { buf: String::new() } }

    fn push(&mut self, t: &str) {
        self.buf.push(' ');
        self.buf.push_str(t);
    }

    pub fn begin_case(&mut self) { self.buf.push_str("\n@@NEET@@ OK"); }
    pub fn end_case(&mut self, ns: u128) {
        self.buf.push_str(&format!(" @{}\n", ns));
        // Flush per case so a crash still tells the grader which case it was.
        std::io::stdout().write_all(self.buf.as_bytes()).unwrap();
        std::io::stdout().flush().unwrap();
        self.buf.clear();
    }

    pub fn len(&mut self, n: usize) { self.push(&n.to_string()); }
    pub fn null(&mut self) { self.push("#"); }
    pub fn int(&mut self, v: i32) { self.push(&v.to_string()); }
    pub fn long(&mut self, v: i64) { self.push(&v.to_string()); }
    pub fn double(&mut self, v: f64) { self.push(&format!("{:?}", v)); }
    pub fn bool(&mut self, v: bool) { self.push(if v { "1" } else { "0" }); }
    pub fn char(&mut self, v: char) { self.push(&(v as u32).to_string()); }

    pub fn string(&mut self, v: &str) {
        let mut t = String::with_capacity(1 + 2 * v.len());
        t.push('s');
        for b in v.bytes() {
            t.push_str(&format!("{:02x}", b));
        }
        self.push(&t);
    }

    pub fn list_node(&mut self, head: &Option<Box<ListNode>>) {
        let mut vals = Vec::new();
        let mut cur = head;
        while let Some(node) = cur {
            vals.push(node.val);
            assert!(vals.len() <= MAX_NODES, "linked list too long: is there a cycle?");
            cur = &node.next;
        }
        self.len(vals.len());
        for v in vals {
            self.int(v);
        }
    }

    pub fn tree_node(&mut self, root: &Option<Rc<RefCell<TreeNode>>>) {
        let mut out: Vec<Option<i32>> = Vec::new();
        let mut queue = std::collections::VecDeque::new();
        queue.push_back(root.clone());
        while let Some(node) = queue.pop_front() {
            match node {
                None => out.push(None),
                Some(n) => {
                    let n = n.borrow();
                    out.push(Some(n.val));
                    assert!(out.len() <= MAX_NODES, "tree too big: is there a cycle?");
                    queue.push_back(n.left.clone());
                    queue.push_back(n.right.clone());
                }
            }
        }
        while let Some(None) = out.last() {
            out.pop();
        }
        self.len(out.len());
        for v in out {
            match v {
                None => self.null(),
                Some(x) => self.int(x),
            }
        }
    }
}
