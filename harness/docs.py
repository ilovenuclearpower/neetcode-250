"""`neet docs`: offline language documentation, no network, no AI.

    neet docs java Deque.pollFirst       Javadoc, read from the JDK's own src.zip
    neet docs python collections.deque   pydoc
    neet docs rust VecDeque::pop_front   /// doc comments from the Rust std sources
    neet docs cpp vector::push_back      cppreference, offline HTML

Every lookup returns a dict: lang, query, title, text (markdown), source, also
(other matches worth trying). `neet docs ... --json` wraps it for the editor.
Where each language's docs live is found automatically; override with
NEET_JDK_SRC (a src.zip), RUST_SRC_PATH (the std `library/` dir, the same
variable rust-analyzer uses) or CPPREFERENCE_DIR (cppreference's html/ dir).
"""
from __future__ import annotations

import html
import io
import os
import re
import shutil
import subprocess
import zipfile
from html.parser import HTMLParser
from pathlib import Path

LANGS = ("java", "python", "rust", "cpp")
ALIASES = {"py": "python", "python3": "python", "c++": "cpp", "cxx": "cpp", "rs": "rust", "jdk": "java"}
MAX_LINES = 160  # a docs page longer than this is cut, with a note; --full shows it all


class DocsError(Exception):
    """A lookup that can't be answered; the message says what to try instead."""


def lookup(lang: str, query: str, full: bool = False) -> dict:
    lang = ALIASES.get(lang.lower(), lang.lower())
    if lang not in LANGS:
        raise DocsError(f"Unknown language '{lang}'. Try one of: {', '.join(LANGS)}.")
    query = query.strip()
    if not query:
        raise DocsError("What should I look up? For example: neet docs java Deque.pollFirst")
    res = {"java": java, "python": python, "rust": rust, "cpp": cpp}[lang](query)
    res.update(lang=lang, query=query)
    res.setdefault("also", [])
    res["text"], res["truncated"] = _clip(res["text"], full)
    return res


def _clip(text: str, full: bool) -> tuple[str, bool]:
    text = re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"
    lines = text.splitlines()
    if full or len(lines) <= MAX_LINES:
        return text, False
    return "\n".join(lines[:MAX_LINES]) + "\n\n… (cut here; add --full for the whole page)\n", True


# ------------------------------------------------------------------ Java

def _jdk_src_zip() -> Path:
    cands = []
    if os.environ.get("NEET_JDK_SRC"):
        cands.append(Path(os.environ["NEET_JDK_SRC"]))
    homes = [os.environ.get("JAVA_HOME")]
    javac = shutil.which("javac") or shutil.which("java")
    if javac:
        homes.append(str(Path(javac).resolve().parents[1]))
    for h in filter(None, homes):
        cands += [Path(h) / "lib" / "src.zip", Path(h) / "lib" / "openjdk" / "lib" / "src.zip"]
    for c in cands:
        if c.is_file():
            return c
    raise DocsError("Couldn't find the JDK's src.zip (it holds the Javadoc). "
                    "Is a JDK on PATH? Or set NEET_JDK_SRC=/path/to/src.zip.")


# Common packages first, so `List` means java.util.List and not java.awt.List.
_JAVA_PREF = ("java.base/java/util/", "java.base/java/lang/", "java.base/java/util/function/",
              "java.base/java/util/stream/", "java.base/java/util/concurrent/", "java.base/java/math/",
              "java.base/java/io/", "java.base/java/time/", "java.base/java/nio/")


def _java_rank(name: str) -> tuple:
    for i, p in enumerate(_JAVA_PREF):
        if name.startswith(p) and "/" not in name[len(p):]:
            return (i, len(name))
    return (len(_JAVA_PREF), 0 if name.startswith("java.base/") else 1, len(name))


_JDOC = re.compile(r"/\*\*(.*?)\*/\s*((?:@[\w.]+(?:\([^()]*(?:\([^()]*\)[^()]*)*\))?\s*)*)([^;{}]*)[;{]", re.S)


def _javadoc_text(raw: str) -> str:
    lines = [re.sub(r"^\s*\* ?", "", l) for l in raw.splitlines()]
    t = "\n".join(lines).strip()
    t = re.sub(r"\{@(?:code|literal)\s+((?:[^{}]|\{[^{}]*\})*)\}", lambda m: f"`{m.group(1).strip()}`", t)
    t = re.sub(r"\{@(?:link|linkplain)\s+([^}\s]+)(?:\s+([^}]*))?\}",
               lambda m: f"`{(m.group(2) or m.group(1)).replace('#', '.').lstrip('.')}`", t)
    t = re.sub(r"\{@inheritDoc\}", "", t)
    t = re.sub(r"\{@\w+\s*([^}]*)\}", r"\1", t)
    t = re.sub(r"@param\s+<(\w+)>", r"@param \1", t)  # type parameters, before tags are stripped
    t = re.sub(r"<sup>(.*?)</sup>", r"^\1", t)
    t = re.sub(r"</?pre>", "\n```\n", t)
    t = re.sub(r"<li>", "\n- ", t)
    t = re.sub(r"<p>|<br\s*/?>|</?[uo]l>|</?dl>|<dt>|<dd>", "\n\n", t, flags=re.I)
    t = re.sub(r"<[^>]+>", "", t)
    t = html.unescape(t)
    # Tag block (@param, @return, @throws ...) as a list.
    t = re.sub(r"^@(param|return|throws|exception|since|see|implSpec|implNote|apiNote)\b\s*",
               lambda m: f"- **{m.group(1)}** ", t, flags=re.M)
    return t


def _java_find(names: list[str], cls_parts: list[str], near: str = "") -> list[str]:
    """Zip entries for a class name, best first. `near` = a package path to prefer (for supertypes)."""
    suffix = "/" + "/".join(cls_parts) + ".java"
    found = [n for n in names if n.endswith(suffix)]
    good = [n for n in found if not re.search(r"/(internal|sun|com/sun|jdk)/", n.split("/", 1)[-1] + "/")]
    found = good or found
    return sorted(found, key=lambda n: (not (near and n.rsplit("/", 1)[0] == near), _java_rank(n)))


def _is_type(decl: str, name: str) -> bool:
    return re.search(rf"\b(class|interface|enum|record|@interface)\s+{re.escape(name)}\b", decl) is not None


def _java_supertypes(decl: str) -> list[str]:
    """`public class PriorityQueue<E> extends AbstractQueue<E> implements Serializable` -> [AbstractQueue, Serializable]"""
    flat = decl
    while re.search(r"<[^<>]*>", flat):
        flat = re.sub(r"<[^<>]*>", "", flat)
    out = []
    for kw in ("extends", "implements"):
        m = re.search(rf"\b{kw}\b(.*?)(?:\bimplements\b|\bpermits\b|$)", flat)
        if m:
            out += [t.strip().split(".")[-1] for t in m.group(1).split(",") if t.strip()]
    return out


def _java_member(z, names, entry: str, name: str, seen: set, depth: int = 0):
    """Documented declarations of `name` in this class, else in its supertypes. -> (entry, [(doc, decl)])"""
    if entry in seen or depth > 4:
        return None
    seen.add(entry)
    src = z.read(entry).decode("utf-8", "replace")
    cls = entry.rsplit("/", 1)[-1][:-5]
    blocks = [(m.group(1), " ".join(m.group(3).split())) for m in _JDOC.finditer(src)]
    blocks = [(d, decl) for d, decl in blocks if not re.match(r"(private|@\w+ private)\b", decl)]
    hits = [(d, decl) for d, decl in blocks if re.search(rf"\b{re.escape(name)}\s*\(", decl)]
    hits = hits or [(d, decl) for d, decl in blocks
                    if re.search(rf"\b{re.escape(name)}\s*(=|$)", decl) and "(" not in decl]
    own = [h for h in hits if "{@inheritDoc}" not in h[0]]
    if own:
        return entry, hits
    # Undocumented or {@inheritDoc}: the real docs are on a supertype.
    head = re.search(rf"^[^\n;{{}}]*\b(?:class|interface|enum|record)\s+{re.escape(cls)}\b[^{{]*", src, re.M)
    for sup in _java_supertypes(" ".join(head.group(0).split()) if head else ""):
        for cand in _java_find(names, [sup], near=entry.rsplit("/", 1)[0])[:1]:
            r = _java_member(z, names, cand, name, seen, depth + 1)
            if r:
                return r[0], hits + r[1] if hits else r[1]
    return (entry, hits) if hits else None


def java(query: str) -> dict:
    q = query.replace("#", ".").replace("()", "")
    q = re.sub(r"\(.*\)$", "", q)
    parts = q.split(".")
    zpath = _jdk_src_zip()
    with zipfile.ZipFile(zpath) as z:
        names = [n for n in z.namelist() if n.endswith(".java")]
        # Longest prefix of the query that names a class file: java.util.Map.Entry -> java/util/Map.java + Entry
        hit = None
        for cut in range(len(parts), 0, -1):
            found = _java_find(names, parts[:cut])
            if found:
                hit, member, others = found[0], parts[cut:], found[1:4]
                break
        if not hit:
            raise DocsError(f"No JDK class called '{parts[0]}'. Java lookups look like Deque, "
                            "Deque.pollFirst, java.util.Map.Entry or HashMap.computeIfAbsent.")
        cls = hit.rsplit("/", 1)[-1][:-5]
        pkg = hit.split("/", 1)[-1].rsplit("/", 1)[0].replace("/", ".")
        also = [o.split("/", 1)[-1][:-5].replace("/", ".") for o in others]
        src = z.read(hit).decode("utf-8", "replace")
        blocks = [(m.group(1), " ".join(m.group(3).split())) for m in _JDOC.finditer(src)]

        if not member:
            doc = next((d for d, decl in blocks if _is_type(decl, cls)), None)
            methods = sorted({m.group(1) for _, decl in blocks
                              for m in [re.search(r"(\w+)\s*\(", decl)] if m and "public" in decl
                              and m.group(1) != cls})
            text = f"# {pkg}.{cls}\n\n" + (_javadoc_text(doc) if doc else "(No class Javadoc.)")
            if methods:
                text += f"\n\n## Methods with docs\n\n{', '.join(methods)}\n\nLook one up: `neet docs java {cls}.<method>`"
            return {"title": f"{pkg}.{cls}", "text": text, "source": f"{zpath}!{hit}", "also": also}

        name = member[-1]
        nested = [(d, decl) for d, decl in blocks if _is_type(decl, name)]
        r = _java_member(z, names, hit, name, set())
    if nested and not r:
        d, decl = nested[0]
        return {"title": f"{pkg}.{cls}.{name}", "text": f"# {pkg}.{cls}.{name}\n\n`{decl}`\n\n{_javadoc_text(d)}",
                "source": f"{zpath}!{hit}", "also": also}
    if not r:
        raise DocsError(f"{pkg}.{cls} has no documented member '{name}', and neither do its supertypes. "
                        f"`neet docs java {cls}` lists its methods.")
    where, hits = r
    text = f"# {pkg}.{cls}.{name}\n"
    if where != hit:
        text += f"\n*Documented on `{where.split('/', 1)[-1][:-5].replace('/', '.')}`.*\n"
    for d, decl in hits:
        body = _javadoc_text(d) if "{@inheritDoc}" not in d or d.strip() != "{@inheritDoc}" else ""
        text += f"\n```java\n{decl}\n```\n\n{body}\n"
    return {"title": f"{pkg}.{cls}.{name}", "text": text, "source": f"{zpath}!{where}", "also": also}


# ------------------------------------------------------------------ Python

def python(query: str) -> dict:
    import pydoc
    try:
        obj, name = pydoc.resolve(query)
    except (ImportError, pydoc.ErrorDuringImport) as e:
        raise DocsError(f"Python has nothing called '{query}'. Try a dotted name like "
                        "collections.deque, heapq.heappush or list.sort.") from e
    text = pydoc.render_doc(obj, f"Python: %s", renderer=pydoc.plaintext)
    text = re.sub(r".\x08", "", text)  # pydoc's overstrike bold
    src = getattr(obj, "__module__", None) or getattr(obj, "__name__", "")
    return {"title": query, "text": f"# {query}\n\n```text\n{text.strip()}\n```", "source": f"pydoc ({src})"}


# ------------------------------------------------------------------ Rust

def _rust_library() -> Path:
    cands = []
    if os.environ.get("RUST_SRC_PATH"):
        cands.append(Path(os.environ["RUST_SRC_PATH"]))
    try:
        sysroot = subprocess.run(["rustc", "--print", "sysroot"], capture_output=True, text=True, timeout=10).stdout.strip()
        if sysroot:
            cands.append(Path(sysroot) / "lib" / "rustlib" / "src" / "rust" / "library")
    except (OSError, subprocess.TimeoutExpired):
        pass
    for c in cands:
        if (c / "core").is_dir() or (c / "library" / "core").is_dir():
            return c if (c / "core").is_dir() else c / "library"
    raise DocsError("Couldn't find the Rust std sources (they hold the docs). On NixOS add "
                    "rustPlatform.rustLibSrc and set RUST_SRC_PATH to it; with rustup run "
                    "`rustup component add rust-src`.")


_RS_TYPE = r"^\s*pub(?:\([^)]*\))?\s+(?:const\s+)?(?:unsafe\s+)?(?:struct|enum|trait|union|type)\s+{name}\b"
_RS_FN = r"^(\s*)(?:pub(?:\([^)]*\))?\s+)?(?:default\s+)?(?:const\s+)?(?:async\s+)?(?:unsafe\s+)?(?:extern\s+\"[^\"]*\"\s+)?fn\s+{name}\b"
_RS_CONTAINER = re.compile(r"^(\s*)(?:unsafe\s+)?(impl\b.*|(?:pub(?:\([^)]*\))?\s+)?(?:const\s+)?(?:unsafe\s+)?trait\b.*)")


def _rs_files(lib: Path):
    for crate in ("core", "alloc", "std"):
        for dirpath, dirs, files in os.walk(lib / crate / "src"):
            dirs[:] = [d for d in dirs if d not in ("tests", "benches")]
            for f in files:
                if f.endswith(".rs"):
                    yield Path(dirpath) / f


def _rs_doc_above(lines: list[str], i: int) -> str:
    """The /// block above line i, skipping #[attributes] (which can span lines)."""
    j, doc = i - 1, []
    while j >= 0:
        s = lines[j].strip()
        if s.startswith("///"):
            doc.append(s[3:][1:] if s[3:].startswith(" ") else s[3:])
        elif doc or s.endswith(("{", "}", ";")) or (s.startswith("//") and not s.startswith("///")):
            break
        j -= 1
    doc.reverse()
    # Hide doctest setup lines ("# use std::...") inside code blocks, as rustdoc does,
    # and turn rustdoc's link syntax into plain text outside them.
    out, in_code = [], False
    for l in doc:
        if l.lstrip().startswith("```"):
            in_code = not in_code
            out.append("```rust" if in_code and l.strip() in ("```", "```rust", "```no_run", "```ignore") else l)
            continue
        if in_code:
            if l.strip() == "#" or l.lstrip().startswith("# "):
                continue
        else:
            if re.match(r"^\s*\[[^\]]+\]:\s", l):  # [Ord]: ../cmp/trait.Ord.html
                continue
            l = re.sub(r"\[(`[^`]+`)\](?:\([^)]*\)|\[[^\]]*\])?", r"\1", l)
            l = re.sub(r"</?code>", "`", l)
        out.append(l)
    return "\n".join(out)


def _rs_signature(lines: list[str], i: int) -> str:
    sig = []
    for l in lines[i:i + 12]:
        sig.append(l.strip())
        if "{" in l or l.rstrip().endswith(";"):
            break
    s = " ".join(sig)
    return re.sub(r"\s*\{.*$", "", s).rstrip(";").strip()


def rust(query: str) -> dict:
    q = re.sub(r"^(std|core|alloc)::", "", query.strip())
    parts = [p for p in re.split(r"::|\.", q.replace("()", "")) if p]
    lib = _rust_library()
    if len(parts) == 1 or parts[-1][:1].isupper():
        name = parts[-1]
        pat = re.compile(_RS_TYPE.format(name=re.escape(name)), re.M)
        found = []
        for f in _rs_files(lib):
            src = f.read_text("utf-8", "replace")
            for m in pat.finditer(src):
                lines = src.splitlines()
                ln = src.count("\n", 0, m.start())
                doc = _rs_doc_above(lines, ln)
                if doc:
                    found.append((len(doc), f, _rs_signature(lines, ln), doc))
        if not found:
            raise DocsError(f"No documented std type or trait called '{name}'. Rust lookups look like "
                            "VecDeque, VecDeque::pop_front, HashMap::entry or Iterator::fold.")
        found.sort(key=lambda t: -t[0])
        _, f, sig, doc = found[0]
        text = f"# {name}\n\n```rust\n{sig}\n```\n\n{doc}"
        methods = _rs_inherent_methods(f.read_text("utf-8", "replace"), name)
        if methods:
            text += f"\n\n## Methods\n\n{', '.join(methods)}\n\nLook one up: `neet docs rust {name}::<method>`"
        return {"title": name, "text": text, "source": str(f),
                "also": [str(o[1].relative_to(lib)) for o in found[1:4]]}

    owner, name = parts[-2], parts[-1]
    found = _rs_methods(lib, owner, name)
    # Vec and String get most of their methods from slices and str (Deref).
    via = {"Vec": "[T]", "String": "str"}.get(owner)
    if not found and via:
        found = _rs_methods(lib, via, name)
    if not found:
        raise DocsError(f"No documented method {owner}::{name} in std. It may come from a trait: "
                        f"try Iterator::{name}, or `neet docs rust {owner}`.")
    found.sort(key=lambda t: (t[0], t[1]))
    _, _, f, container, sig, doc = found[0]
    text = f"# {owner}::{name}\n\n*in `{container}`*\n\n```rust\n{sig}\n```\n\n{doc}"
    return {"title": f"{owner}::{name}", "text": text, "source": str(f),
            "also": sorted({o[3] for o in found[1:] if o[3] != container})[:3]}


def _rs_inherent_methods(src: str, owner: str) -> list[str]:
    """Public fns in `impl ... Owner<...> {` blocks (not trait impls) of one file."""
    names, inside = set(), None
    head = re.compile(rf"^(\s*)impl(?:<.*>)?\s+(?:const\s+)?{re.escape(owner)}\b(?!.*\bfor\b)")
    for line in src.splitlines():
        m = head.match(line)
        if m:
            inside = len(m.group(1))
            continue
        if inside is not None:
            if line.strip() == "}" and len(line) - len(line.lstrip()) == inside:
                inside = None
                continue
            f = re.match(rf"^\s{{{inside + 4}}}pub\s+(?:const\s+)?(?:unsafe\s+)?fn\s+(\w+)", line)
            if f:
                names.add(f.group(1))
    return sorted(names)


def _rs_methods(lib: Path, owner: str, name: str) -> list:
    fn_pat = re.compile(_RS_FN.format(name=re.escape(name)), re.M)
    owner_re = re.compile(rf"(?<![\w]){re.escape(owner)}(?![\w])")
    found = []
    for f in _rs_files(lib):
        src = f.read_text("utf-8", "replace")
        if name not in src or owner not in src:
            continue
        lines = src.splitlines()
        for m in fn_pat.finditer(src):
            ln = src.count("\n", 0, m.start())
            indent = len(m.group(1))
            # The impl/trait block this fn sits in: nearest less-indented impl/trait line above.
            container = None
            for k in range(ln - 1, -1, -1):
                c = _RS_CONTAINER.match(lines[k])
                if c and len(c.group(1)) < indent:
                    container = c.group(2)
                    break
            if not container or not owner_re.search(container.split(" where ")[0]):
                continue
            # Prefer `impl Owner` / `trait Owner` over `impl SomeTrait for Owner`.
            direct = re.match(rf"(?:impl(?:<.*?>)?\s+(?:const\s+)?{re.escape(owner)}(?![\w])|(?:pub\s+)?(?:const\s+)?(?:unsafe\s+)?trait\s+{re.escape(owner)}\b)", container) is not None
            doc = _rs_doc_above(lines, ln)
            if doc:
                found.append((not direct, -len(doc), f, container.rstrip("{ ").strip(), _rs_signature(lines, ln), doc))
    return found


# ------------------------------------------------------------------ C++

def _cppref_root() -> Path:
    cands = []
    if os.environ.get("CPPREFERENCE_DIR"):
        cands.append(Path(os.environ["CPPREFERENCE_DIR"]))
    user = os.environ.get("USER", "")
    for base in ("~/.nix-profile", f"/etc/profiles/per-user/{user}", "/run/current-system/sw", "/usr"):
        cands.append(Path(base).expanduser() / "share" / "cppreference" / "doc" / "html")
    for c in cands:
        if (c / "en" / "cpp").is_dir():
            return c
        if (c / "cpp").is_dir() and c.name == "en":
            return c.parent
    raise DocsError("Couldn't find offline cppreference. On NixOS install the cppreference-doc "
                    "package (or set CPPREFERENCE_DIR to its share/cppreference/doc/html).")


class _CppText(HTMLParser):
    """cppreference page -> rough markdown: content only, no navbars or editor links."""
    SKIP_CLASSES = ("t-navbar", "editsection", "printfooter", "catlinks", "t-dcl-rev-aux", "toc")

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = io.StringIO()
        self.in_content = False
        self.depth = 0
        self.skip_depth = None
        self.pre = 0
        self.title = ""
        self._h1 = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "h1" and a.get("id") == "firstHeading":
            self._h1 = True
        if a.get("id") == "mw-content-text":
            self.in_content = True
            self.depth = 0
        if not self.in_content:
            return
        if tag not in ("br", "img", "hr", "meta", "link", "input"):
            self.depth += 1
        cls = a.get("class", "") or ""
        if self.skip_depth is None and (tag in ("script", "style") or any(c in cls.split() for c in self.SKIP_CLASSES)):
            self.skip_depth = self.depth
        if self.skip_depth is not None:
            return
        w = self.out.write
        if tag in ("h2", "h3", "h4"):
            w("\n\n" + "#" * int(tag[1]) + " ")
        elif tag in ("p", "div", "table", "dl"):
            w("\n")
        elif tag == "tr":
            w("\n")
        elif tag in ("td", "th"):
            w(" ")
        elif tag == "li":
            w("\n- ")
        elif tag == "br":
            w("\n")
        elif tag == "pre":
            self.pre += 1
            w("\n```cpp\n")

    def handle_endtag(self, tag):
        if tag == "h1" and self._h1:
            self._h1 = False
        if not self.in_content:
            return
        if self.skip_depth is None and tag == "pre":
            self.pre -= 1
            self.out.write("\n```\n")
        if tag not in ("br", "img", "hr", "meta", "link", "input"):
            if self.skip_depth is not None and self.depth == self.skip_depth:
                self.skip_depth = None
            self.depth -= 1
            if self.depth <= 0:
                self.in_content = False

    def handle_data(self, data):
        if self._h1:
            self.title += data
        if not self.in_content or self.skip_depth is not None:
            return
        self.out.write(data if self.pre else re.sub(r"\s+", " ", data))

    def text(self) -> str:
        t = self.out.getvalue()
        t = re.sub(r"\[edit\]|Run this code", "", t)
        out, in_code = [], False
        for l in t.splitlines():
            if l.startswith("```"):
                in_code = not in_code
            out.append(l.rstrip() if in_code else l.strip())  # tables leave stray indentation
        t = "\n".join(out)
        t = re.sub(r"\n{3,}", "\n\n", t)
        return t.strip()


def cpp(query: str) -> dict:
    root = _cppref_root()
    q = re.sub(r"^std::", "", query.strip()).replace("()", "")
    q = re.sub(r"<.*?>", "", q)  # vector<int>::push_back -> vector::push_back
    parts = [p for p in re.split(r"::|\.|/", q) if p]
    base = root / "en" / "cpp"
    pages = [p for p in base.rglob("*.html")]
    want = "/".join(parts)

    def rel(p: Path) -> str:
        return p.relative_to(base).with_suffix("").as_posix()

    exact = [p for p in pages if rel(p) == want or rel(p).endswith("/" + want)]
    if not exact and len(parts) > 1:  # e.g. priority_queue::push lives at container/priority_queue/push
        exact = [p for p in pages if rel(p).endswith("/" + parts[-1]) and parts[0] in rel(p).split("/")]
    loose = [p for p in pages if rel(p).rsplit("/", 1)[-1] == parts[-1]] if not exact else []
    hits = sorted(exact or loose, key=lambda p: ("experimental" in rel(p), rel(p).startswith("header/"), len(rel(p))))
    if not hits:
        raise DocsError(f"cppreference has no page for '{query}'. C++ lookups look like vector, "
                        "vector::push_back, unordered_map::find, priority_queue or sort.")
    page = hits[0]
    parser = _CppText()
    parser.feed(page.read_text("utf-8", "replace"))
    title = " ".join(parser.title.split()) or rel(page)
    return {"title": title, "text": f"# {title}\n\n{parser.text()}", "source": str(page),
            "also": [rel(p).replace("/", "::") for p in hits[1:4]]}
