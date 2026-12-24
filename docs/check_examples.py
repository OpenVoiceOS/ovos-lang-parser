"""Compare the docs with the source, without an import of the package.

Checks: each `call  # result` line against an assertion of the test suite, the
reference headings and imports against the module, the coverage table and the
language count against the wordlists. Exits 1 on a difference.
"""
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
FUNCTIONS = ("extract_langcode", "extract_language", "pronounce_lang")
RES = {p.parent.name: json.loads(p.read_text(encoding="utf-8"))
       for p in (ROOT / "ovos_lang_parser" / "res").glob("*/langs.json")}
MODULE = ast.parse((ROOT / "ovos_lang_parser" / "__init__.py").read_text(encoding="utf-8"))
TESTS = ast.parse((ROOT / "test" / "test_lang_parser.py").read_text(encoding="utf-8"))

errors = []


def literal(node):
    try:
        return ast.literal_eval(node)
    except ValueError:
        return None


def call_key(node):
    """(function, args) of a call of a public function with literal arguments."""
    if isinstance(node, ast.Call) and getattr(node.func, "id", None) in FUNCTIONS:
        args = tuple(literal(a) for a in node.args)
        if all(isinstance(a, str) for a in args):
            return (node.func.id, args)
    return None


def test_facts():
    """(function, args) -> result, as the test suite asserts it."""
    facts = {}
    for node in TESTS.body:
        if isinstance(node, ast.Assign) and node.targets[0].id == "EXTRACTION_SAMPLES":
            for lang, name, code in literal(node.value):
                facts[("extract_langcode", (name, lang))] = (code, 1.0)
        if isinstance(node, ast.Assign) and node.targets[0].id == "PRONUNCIATION_SAMPLES":
            for lang, code, name in literal(node.value):
                facts[("pronounce_lang", (code, lang))] = name
    for func in (n for n in ast.walk(TESTS) if isinstance(n, ast.FunctionDef)):
        bound = {}
        for node in sorted((n for n in ast.walk(func) if hasattr(n, "lineno")),
                           key=lambda n: n.lineno):
            if isinstance(node, ast.Assign) and call_key(node.value):
                bound[getattr(node.targets[0], "id", None)] = call_key(node.value)
            elif isinstance(node, ast.Call) and getattr(node.func, "attr", None) == "assertEqual":
                got, want = node.args[0], literal(node.args[1])
                key = call_key(got) or bound.get(getattr(got, "id", None))
                if key and want is not None:
                    facts[key] = want
            # loops over (text, lang, code) triples assert confidence 1.0
            elif isinstance(node, (ast.List, ast.Tuple)) and func.name in (
                    "test_name_in_natural_sentence", "test_accented_name_embedded"):
                triple = literal(node)
                if triple and len(triple) == 3 and all(isinstance(x, str) for x in triple):
                    facts[("extract_langcode", triple[:2])] = (triple[2], 1.0)
    return facts


def wordlist_value(node):
    """Result of `get_lang_data("<lang>")["<name>"]`, read from the wordlist."""
    lang, name = node.value.args[0].value, node.slice.value
    for code, names in RES[lang].items():
        if name == names or (isinstance(names, list) and name in names):
            return code
    return None


def check_examples(facts):
    count = 0
    for page in PAGES:
        for block in re.findall(r"^```python\n(.*?)^```", page.read_text(encoding="utf-8"), re.S | re.M):
            lines = block.splitlines()
            for node in ast.parse(block).body:
                if isinstance(node, ast.ImportFrom) and node.module == "ovos_lang_parser":
                    for alias in node.names:
                        if alias.name not in public_names():
                            errors.append(f"{page.name}: no public name {alias.name}")
                if not isinstance(node, ast.Expr):
                    continue
                _, mark, comment = lines[node.end_lineno - 1].rpartition("  # ")
                if not mark:
                    errors.append(f"{page.name}: {ast.unparse(node)} has no result comment")
                    continue
                want = literal(ast.parse(comment.strip(), mode="eval").body)
                if isinstance(node.value, ast.Subscript):
                    got = wordlist_value(node.value)
                else:
                    got = facts.get(call_key(node.value))
                count += 1
                if got != want:
                    errors.append(f"{page.name}: {ast.unparse(node)} -> page {want!r}, source {got!r}")
    print(f"examples compared: {count}")


def public_names():
    names = {n.name for n in MODULE.body if isinstance(n, ast.FunctionDef) and not n.name.startswith("_")}
    return names | {"LANGS"}


def check_reference():
    signatures = {
        f"{n.name}({ast.unparse(n.args)}) -> {ast.unparse(n.returns)}"
        for n in MODULE.body if isinstance(n, ast.FunctionDef) and not n.name.startswith("_")}
    api = (ROOT / "docs" / "api.md").read_text(encoding="utf-8")
    documented = set(re.findall(r"^### `(\w+\(.*)`$", api, re.M))
    for signature in sorted(signatures ^ documented):
        errors.append(f"api.md: signature differs: {signature}")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    table = readme.split("## Public names")[1].split("\n## ")[0]
    listed = set(re.findall(r"^\| `(\w+)` \|", table, re.M))
    for name in sorted(listed ^ public_names()):
        errors.append(f"README.md: public names table differs: {name}")
    print(f"signatures compared: {len(signatures)}, public names compared: {len(public_names())}")


def check_coverage():
    page = (ROOT / "docs" / "coverage.md").read_text(encoding="utf-8")
    seen = set()
    for tag, wordlist, entries, regional in re.findall(
            r"^\| `([\w-]+)` \|[^|]*\| `(\w+)` \| (\d+) \| ([^|]+) \|$", page, re.M):
        seen.add(wordlist)
        if tag.split("-")[0] != wordlist or wordlist not in RES:
            errors.append(f"coverage.md: {tag} does not use a wordlist {wordlist}")
            continue
        codes = sorted(c for c in RES[wordlist] if "-" in c)
        want_regional = ", ".join(f"`{c}`" for c in codes) or "none"
        if (int(entries), regional.strip()) != (len(RES[wordlist]), want_regional):
            errors.append(f"coverage.md: {tag}: page {entries} {regional.strip()}, "
                          f"source {len(RES[wordlist])} {want_regional}")
    for lang in sorted(set(RES) - seen):
        errors.append(f"coverage.md: no row for {lang}")
    for tag in re.findall(r"^\| `([\w-]+)` \|[^|]*\| not supported \|", page, re.M):
        if tag.split("-")[0] in RES:
            errors.append(f"coverage.md: {tag} has a wordlist")
    for page_path in PAGES:
        for number in re.findall(r"\b(\d+) languages\b", page_path.read_text(encoding="utf-8")):
            if int(number) != len(RES):
                errors.append(f"{page_path.name}: {number} languages, source {len(RES)}")
    print(f"wordlists compared: {len(RES)}")


check_examples(test_facts())
check_reference()
check_coverage()
for error in errors:
    print(error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
