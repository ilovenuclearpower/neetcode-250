// Runtime for the generated Java drivers. You never need to edit this.
// Wire format is documented in runtime/rust/neet_rt.rs.
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

public final class NeetIO {
    private static final int MAX_NODES = 2_000_000;
    private final String[] toks;
    private int pos = 0;
    private final PrintStream out;
    private final StringBuilder buf = new StringBuilder();

    public NeetIO() throws IOException {
        String all = new String(System.in.readAllBytes(), StandardCharsets.UTF_8).trim();
        toks = all.isEmpty() ? new String[0] : all.split("\\s+");
        out = new PrintStream(new FileOutputStream(FileDescriptor.out), false, StandardCharsets.UTF_8);
    }

    private String tok() { return toks[pos++]; }

    public int len() { return Integer.parseInt(tok()); }
    public int readInt() { return Integer.parseInt(tok()); }
    public long readLong() { return Long.parseLong(tok()); }
    public double readDouble() { return Double.parseDouble(tok()); }
    public boolean readBool() { return tok().equals("1"); }
    public char readChar() { return (char) Integer.parseInt(tok()); }

    public String readString() {
        String hex = tok().substring(1);
        byte[] b = new byte[hex.length() / 2];
        for (int i = 0; i < b.length; i++) b[i] = (byte) Integer.parseInt(hex.substring(2 * i, 2 * i + 2), 16);
        return new String(b, StandardCharsets.UTF_8);
    }

    public Integer readOptInt() {
        String t = tok();
        return t.equals("#") ? null : Integer.valueOf(t);
    }

    public ListNode readListNode() {
        int n = len();
        int[] vals = new int[n];
        for (int i = 0; i < n; i++) vals[i] = readInt();
        ListNode head = null;
        for (int i = n - 1; i >= 0; i--) head = new ListNode(vals[i], head);
        return head;
    }

    // 141: values, then pos; the tail links back to node pos (-1: no cycle).
    public ListNode readCycleList() {
        int n = len();
        ListNode[] nodes = new ListNode[n];
        for (int i = 0; i < n; i++) nodes[i] = new ListNode(readInt());
        for (int i = 0; i + 1 < n; i++) nodes[i].next = nodes[i + 1];
        int pos = readInt();
        if (n > 0 && pos >= 0) nodes[n - 1].next = nodes[pos];
        return n == 0 ? null : nodes[0];
    }

    public TreeNode readTreeNode() {
        int n = len();
        Integer[] vals = new Integer[n];
        for (int i = 0; i < n; i++) vals[i] = readOptInt();
        if (n == 0 || vals[0] == null) return null;
        TreeNode root = new TreeNode(vals[0]);
        ArrayDeque<TreeNode> q = new ArrayDeque<>();
        q.add(root);
        int i = 1;
        while (i < n) {
            TreeNode node = q.poll();
            if (vals[i] != null) { node.left = new TreeNode(vals[i]); q.add(node.left); }
            i++;
            if (i < n) {
                if (vals[i] != null) { node.right = new TreeNode(vals[i]); q.add(node.right); }
                i++;
            }
        }
        return root;
    }

    // ---- writing ----
    private void push(String t) { buf.append(' ').append(t); }

    public void beginCase() { buf.append("\n@@NEET@@ OK"); }
    public void endCase(long ns) {
        buf.append(" @").append(ns).append('\n');
        out.print(buf);
        out.flush();
        buf.setLength(0);
    }

    public void writeLen(int n) { push(Integer.toString(n)); }
    public void writeNull() { push("#"); }
    public void writeInt(int v) { push(Integer.toString(v)); }
    public void writeLong(long v) { push(Long.toString(v)); }
    public void writeDouble(double v) { push(Double.toString(v)); }
    public void writeBool(boolean v) { push(v ? "1" : "0"); }
    public void writeChar(char v) { push(Integer.toString(v)); }

    public void writeString(String v) {
        if (v == null) { writeNull(); return; }
        StringBuilder t = new StringBuilder("s");
        for (byte b : v.getBytes(StandardCharsets.UTF_8)) t.append(String.format("%02x", b & 0xff));
        push(t.toString());
    }

    public void writeListNode(ListNode head) {
        ArrayList<Integer> vals = new ArrayList<>();
        for (ListNode c = head; c != null; c = c.next) {
            vals.add(c.val);
            if (vals.size() > MAX_NODES) throw new IllegalStateException("linked list too long: is there a cycle?");
        }
        writeLen(vals.size());
        for (int v : vals) writeInt(v);
    }

    public void writeTreeNode(TreeNode root) {
        ArrayList<Integer> outv = new ArrayList<>();
        ArrayDeque<Optional<TreeNode>> q = new ArrayDeque<>();
        q.add(Optional.ofNullable(root));
        while (!q.isEmpty()) {
            Optional<TreeNode> o = q.poll();
            if (o.isEmpty()) { outv.add(null); continue; }
            TreeNode n = o.get();
            outv.add(n.val);
            if (outv.size() > MAX_NODES) throw new IllegalStateException("tree too big: is there a cycle?");
            q.add(Optional.ofNullable(n.left));
            q.add(Optional.ofNullable(n.right));
        }
        while (!outv.isEmpty() && outv.get(outv.size() - 1) == null) outv.remove(outv.size() - 1);
        writeLen(outv.size());
        for (Integer v : outv) { if (v == null) writeNull(); else writeInt(v); }
    }
}
