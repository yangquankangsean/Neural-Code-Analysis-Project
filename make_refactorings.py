"""
Variants step 1: three behaviour-preserving refactorings of every sample (RQ2).

For each of the 600 samples in outputs/labelled.jsonl (code already without comments/docstrings),
Tree-sitter finds the places to change and the change is made as a text edit, so nothing else in
the code moves (no reformatting):

  rename        every local variable, helper parameter and helper-function name the code itself defines
                gets a neutral name (var_1, var_2, ... / func_1, ...), in order of first appearance. Not
                renamed: the entry function and its parameters (they are the interface the task
                specifies), imports, builtins, attribute names, dunder names, and any name used as a
                keyword argument (by the code, the tests or the extra inputs).
  control_flow  if/else (no elif): condition negated and the two branches swapped
                  if c: A else: B   ->   if not (c): B else: A
                while c (no else):  while True: if not (c): break ...
                for v in range(a, b[, step]) -> v = a; v_stop = b; while v < v_stop: ...; v += step
                  (only without continue/else, positive literal step, v not re-bound in the body and
                   not used after the loop)
                if c: ... return/raise   (followed by more code) -> the rest goes into an explicit else
                Nested candidates: the innermost ones are changed (edits never overlap).
  dead_code     unreachable code inserted at the start of the entry function's body
                (inside the function, not an unused helper: Moon et al. already tested that):
                  if False:
                      return None

Every variant is then checked: it must give the same test result (pass/fail/error/timeout) and the
same output on every input the label is based on (tests + extra inputs) as the original sample.
  status  ok                 usable
          unchanged          nothing to change in this sample (e.g. no if/else and no while)
          behaviour_changed  rejected: some result differs (listed in `reason`)
          parse_error        rejected: the edited code doesn't parse

Usage:   python make_refactorings.py [--limit N]
Output:  outputs/refactorings.jsonl   one line per sample x variant:
             sample_id, task_id, label, variant, status, n_edits, code, reason
Free: no API calls.   Needs: pip install tree-sitter==0.27.0 tree-sitter-python==0.25.0
"""
import argparse
import builtins
import json
import keyword
import re
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

import tree_sitter_python
from tree_sitter import Language, Parser

from build_references import entry_point, literal_calls, run_on_inputs
from run_tests import run_tests

VARIANTS = ["rename", "control_flow", "dead_code"]
DEAD_CODE = ["if False:", "    return None"]       # lines inserted, indented to the body's level
INDENT = "    "                                    # extra indentation for new nested lines
WORKERS = 8

PARSER = Parser(Language(tree_sitter_python.language()))
BUILTIN_NAMES = set(dir(builtins)) | set(keyword.kwlist) | {"self", "cls"}


# ---------- tree helpers -------------------------------------------------------------------
def parse(code):
    tree = PARSER.parse(code.encode("utf-8"))
    return tree, tree.root_node.has_error


def walk(node):
    yield node
    for child in node.children:
        yield from walk(child)


def text(node, src):
    return src[node.start_byte:node.end_byte].decode("utf-8")


def apply_edits(src, edits):
    """edits: (start_byte, end_byte, new_text), non-overlapping."""
    for start, end, new in sorted(edits, reverse=True):
        src = src[:start] + new.encode("utf-8") + src[end:]
    return src.decode("utf-8")


def find_entry(root, src, name):
    for n in walk(root):
        if n.type == "function_definition" and text(n.child_by_field_name("name"), src) == name:
            return n
    return None


# ---------- rename -------------------------------------------------------------------------
def binding_identifiers(node):
    """Identifier nodes inside a binding target (x, (a, b), [a, *b], ...)."""
    if node is None:
        return []
    if node.type == "identifier":
        return [node]
    if node.type in ("pattern_list", "tuple_pattern", "list_pattern", "list_splat_pattern",
                     "parenthesized_expression", "tuple", "list"):
        return [i for c in node.named_children for i in binding_identifiers(c)]
    return []          # attribute (a.b = ...), subscript (a[i] = ...): not a new name


def bound_names(root, src):
    """Names the code itself defines, in order of first appearance."""
    found = []
    for n in walk(root):
        t = n.type
        if t == "function_definition":
            found.append(n.child_by_field_name("name"))
        elif t in ("parameters", "lambda_parameters"):
            for p in n.named_children:
                if p.type == "identifier":
                    found.append(p)
                elif p.type in ("default_parameter", "typed_default_parameter"):
                    found.append(p.child_by_field_name("name"))
                elif p.type == "typed_parameter":
                    found += [c for c in p.named_children if c.type == "identifier"][:1]
                    found += [i for c in p.named_children if c.type in ("list_splat_pattern", "dictionary_splat_pattern")
                              for i in c.named_children if i.type == "identifier"]
                elif p.type in ("list_splat_pattern", "dictionary_splat_pattern"):
                    found += [c for c in p.named_children if c.type == "identifier"]
        elif t in ("assignment", "augmented_assignment"):
            found += binding_identifiers(n.child_by_field_name("left"))
        elif t in ("for_statement", "for_in_clause"):
            found += binding_identifiers(n.child_by_field_name("left"))
        elif t == "named_expression":
            found.append(n.child_by_field_name("name"))
        elif t == "as_pattern_target" or (t == "as_pattern" and n.child_by_field_name("alias")):
            target = n if t == "as_pattern_target" else n.child_by_field_name("alias")
            found += [i for i in walk(target) if i.type == "identifier"]
    names = []
    for node in found:
        if node is not None:
            name = text(node, src)
            if name not in names:
                names.append(name)
    return names


def protected_names(root, src, entry, keyword_names):
    keep = {entry} | BUILTIN_NAMES | set(keyword_names)
    for n in walk(root):
        if n.type in ("import_statement", "import_from_statement", "future_import_statement"):
            keep |= {text(i, src) for i in walk(n) if i.type == "identifier"}
        elif n.type == "keyword_argument":
            keep.add(text(n.child_by_field_name("name"), src))
        elif n.type == "class_definition":            # classes: leave every name inside alone
            keep |= {text(i, src) for i in walk(n) if i.type == "identifier"}
        elif n.type in ("global_statement", "nonlocal_statement"):
            pass                                       # renamed consistently with the rest
    return keep


def refactor_rename(code, entry, keyword_names):
    src = code.encode("utf-8")
    tree, _ = parse(code)
    root = tree.root_node
    keep = protected_names(root, src, entry, keyword_names)
    fn = find_entry(root, src, entry)
    if fn is not None:        # the entry function's parameters are part of its interface (the task's spec)
        params = fn.child_by_field_name("parameters")
        keep |= {name for name in bound_names(params, src)}
    defined_funcs = {text(n.child_by_field_name("name"), src) for n in walk(root) if n.type == "function_definition"}
    targets = [n for n in bound_names(root, src) if n not in keep and not (n.startswith("__") and n.endswith("__"))]
    used = {text(n, src) for n in walk(root) if n.type == "identifier"}
    new, counters = {}, Counter()
    for name in targets:
        kind = "func" if name in defined_funcs else "var"
        while True:
            counters[kind] += 1
            candidate = f"{kind}_{counters[kind]}"
            if candidate not in used:
                break
        new[name] = candidate
    edits = []
    for n in walk(root):
        if n.type != "identifier" or text(n, src) not in new:
            continue
        parent = n.parent
        if parent is not None and parent.type == "attribute" and parent.child_by_field_name("attribute") == n:
            continue                                   # obj.name: an attribute, not our variable
        if parent is not None and parent.type == "keyword_argument" and parent.child_by_field_name("name") == n:
            continue
        edits.append((n.start_byte, n.end_byte, new[text(n, src)]))
    return apply_edits(src, edits), len(new)


# ---------- control flow -------------------------------------------------------------------
def line_indent(src, node):
    line_start = src.rfind(b"\n", 0, node.start_byte) + 1
    return src[line_start:node.start_byte].decode("utf-8")


def gap(src, node):
    """A space if the node directly follows a keyword (`while(b):`, `if(c):`), else nothing."""
    return "" if src[node.start_byte - 1:node.start_byte].isspace() else " "


def on_own_line(src, block):
    """True if the block starts on a new line (not `if c: return x` on one line)."""
    line_start = src.rfind(b"\n", 0, block.start_byte) + 1
    return src[line_start:block.start_byte].strip() == b""


def own_statements(node):
    """Nodes inside a loop body that belong to that loop (not to a nested loop, function or class)."""
    for child in node.children:
        yield child
        if child.type not in ("for_statement", "while_statement", "function_definition", "lambda",
                              "class_definition"):
            yield from own_statements(child)


def for_range_to_while(n, src, used):
    """`for v in range(a, b[, step]): body` -> `v = a / v_stop = b / while v < v_stop: body; v += step`,
    only when that is clearly equivalent; otherwise None."""
    var, it, body = n.child_by_field_name("left"), n.child_by_field_name("right"), n.child_by_field_name("body")
    if var is None or var.type != "identifier" or n.child_by_field_name("alternative") is not None:
        return None
    if it is None or it.type != "call" or text(it.child_by_field_name("function"), src) != "range":
        return None
    args = it.child_by_field_name("arguments").named_children
    if not 1 <= len(args) <= 3 or any(a.type in ("keyword_argument", "list_splat", "dictionary_splat") for a in args):
        return None
    step = "1"
    if len(args) == 3:
        step = text(args[2], src)
        if not (args[2].type == "integer" and int(step, 0) > 0):
            return None
    start, stop = ("0", text(args[0], src)) if len(args) == 1 else (text(args[0], src), text(args[1], src))
    if not on_own_line(src, body):
        return None
    name = text(var, src)
    for s in own_statements(body):
        if s.type == "continue_statement":
            return None                                # would skip the increment
    for s in walk(body):                               # the loop variable must not be re-bound in the body
        if s.type in ("assignment", "augmented_assignment", "for_statement", "for_in_clause", "named_expression") \
                and any(text(i, src) == name for i in binding_identifiers(
                    s.child_by_field_name("left") or s.child_by_field_name("name"))):
            return None
    scope = n.parent
    while scope is not None and scope.type not in ("function_definition", "module"):
        scope = scope.parent
    if scope is not None and any(i.type == "identifier" and text(i, src) == name and i.start_byte >= n.end_byte
                                 for i in walk(scope)):
        return None                                    # the variable is used after the loop
    stop_name = f"{name}_stop"
    while stop_name in used:
        stop_name += "_"
    used.add(stop_name)
    ind, body_ind = line_indent(src, n), line_indent(src, body)
    new = (f"{name} = {start}\n{ind}{stop_name} = {stop}\n{ind}while {name} < {stop_name}:\n"
           f"{body_ind}{text(body, src)}\n{body_ind}{name} += {step}")
    return (n.start_byte, n.end_byte, new)


def guard_to_else(n, src):
    """`if c: ...return/raise` followed by more statements -> the rest moves into an explicit else.
    Equivalent because the if-branch always leaves; None when not applicable."""
    if n.children_by_field_name("alternative") or n.parent is None or n.parent.type not in ("block", "module"):
        return None
    body = n.child_by_field_name("consequence")
    last = body.named_children[-1] if body.named_children else None
    if last is None or last.type not in ("return_statement", "raise_statement"):
        return None
    rest = []
    sib = n.next_named_sibling
    while sib is not None:
        rest.append(sib)
        sib = sib.next_named_sibling
    if not rest or n.parent.type == "module":
        return None
    if any(s.type == "string" and s.start_point[0] != s.end_point[0] for r in rest for s in walk(r)):
        return None                                    # re-indenting would change a multi-line string
    ind = line_indent(src, n)
    start = src.rfind(b"\n", 0, rest[0].start_byte) + 1
    lines = src[start:rest[-1].end_byte].decode("utf-8").split("\n")
    moved = "\n".join(INDENT + l if l.strip() else l for l in lines)
    return (n.end_byte, rest[-1].end_byte, f"\n{ind}else:\n{moved}")


def refactor_control_flow(code):
    src = code.encode("utf-8")
    tree, _ = parse(code)
    candidates = []
    for n in walk(tree.root_node):
        if n.type == "if_statement":
            alts = n.children_by_field_name("alternative")
            if len(alts) != 1 or alts[0].type != "else_clause":
                continue                               # no else, or has elif
            cond, body_a, body_b = n.child_by_field_name("condition"), n.child_by_field_name("consequence"), \
                alts[0].child_by_field_name("body")
            if not (on_own_line(src, body_a) and on_own_line(src, body_b)) or \
                    line_indent(src, body_a) != line_indent(src, body_b):
                continue
            edits = [(cond.start_byte, cond.end_byte, f"{gap(src, cond)}not ({text(cond, src)})"),
                     (body_a.start_byte, body_a.end_byte, text(body_b, src)),
                     (body_b.start_byte, body_b.end_byte, text(body_a, src))]
            candidates.append((n.start_byte, n.end_byte, edits))
        elif n.type == "while_statement":
            if n.child_by_field_name("alternative") is not None:
                continue                               # while ... else: break would skip the else
            cond, body = n.child_by_field_name("condition"), n.child_by_field_name("body")
            if not on_own_line(src, body):
                continue
            ind = line_indent(src, body)
            guard = f"if not ({text(cond, src)}):\n{ind}{INDENT}break\n{ind}"
            # the edits touch only the header and the start of the body, so nested candidates
            # inside the body stay possible
            candidates.append((cond.start_byte, body.start_byte,
                               [(cond.start_byte, cond.end_byte, gap(src, cond) + "True"), (body.start_byte, body.start_byte, guard)]))
    used = {text(i, src) for i in walk(tree.root_node) if i.type == "identifier"}
    for n in walk(tree.root_node):
        if n.type == "for_statement":
            edit = for_range_to_while(n, src, used)
            if edit:
                candidates.append((n.start_byte, n.end_byte, [edit]))
        elif n.type == "if_statement":
            edit = guard_to_else(n, src)
            if edit:
                candidates.append((edit[0], edit[1], [edit]))

    def touch(a, b):
        """Edits a and b (start, end) conflict: they overlap, or an insertion lies inside/at the edge of the other."""
        if a[0] == a[1] or b[0] == b[1]:
            return b[0] <= a[0] <= b[1] or a[0] <= b[0] <= a[1]
        return a[0] < b[1] and b[0] < a[1]

    accepted, n = [], 0
    for _, _, edits in sorted(candidates, key=lambda c: c[1] - c[0]):          # innermost first
        if any(touch((s, e), (s2, e2)) for s, e, _ in edits for s2, e2, _ in accepted):
            continue
        accepted += edits
        n += 1
    return apply_edits(src, accepted), n


# ---------- dead code ----------------------------------------------------------------------
def refactor_dead_code(code, entry):
    src = code.encode("utf-8")
    tree, _ = parse(code)
    fn = find_entry(tree.root_node, src, entry)
    if fn is None:
        return code, 0
    body = fn.child_by_field_name("body")
    if not on_own_line(src, body):
        return code, 0
    ind = line_indent(src, body)
    insert = "".join(line + "\n" + ind for line in DEAD_CODE)
    return apply_edits(src, [(body.start_byte, body.start_byte, insert)]), 1


# ---------- checking -----------------------------------------------------------------------
def same_outputs(a, b):
    if a is None or b is None:
        return a is b
    return len(a) == len(b) and all(x == y or "TIMEOUT" in (x, y) for x, y in zip(a, b))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None, help="only the first N samples (pilot)")
    ap.add_argument("--data", default="data/mceval_hard_python.parquet")
    ap.add_argument("--samples", default="outputs/labelled.jsonl")
    ap.add_argument("--references", default="outputs/references.jsonl")
    ap.add_argument("--out", default="outputs/refactorings.jsonl")
    args = ap.parse_args()

    import pandas as pd
    tasks = {int(r.task_id): {"prompt": r.prompt, "tests": r.tests} for r in pd.read_parquet(args.data).itertuples()}
    with open(args.references, encoding="utf-8") as f:
        refs = {r["task_id"]: r for r in map(json.loads, f) if r["has_reference"]}
    with open(args.samples, encoding="utf-8") as f:
        samples = [json.loads(l) for l in f if l.strip()][:args.limit]

    def inputs_and_keywords(tid):
        name = entry_point(tasks[tid]["prompt"])
        calls = [literal_calls(t, {name})[0] for t in refs[tid]["compared_inputs"]]
        kw = {k for _, kwargs in calls for k in kwargs}
        kw |= set(re.findall(r"\b([A-Za-z_]\w*)\s*=(?!=)", tasks[tid]["tests"]))   # keyword args in the tests
        return name, calls, kw

    def work(s):
        tid = s["task_id"]
        t = tasks[tid]
        name, calls, kw = inputs_and_keywords(tid)
        original_out = run_on_inputs(t["prompt"], s["code"], name, calls)
        results = []
        for variant in VARIANTS:
            if variant == "rename":
                code, n = refactor_rename(s["code"], name, kw)
            elif variant == "control_flow":
                code, n = refactor_control_flow(s["code"])
            else:
                code, n = refactor_dead_code(s["code"], name)
            row = {"sample_id": s["sample_id"], "task_id": tid, "label": s["label"], "variant": variant,
                   "status": "ok", "n_edits": n, "code": code, "reason": ""}
            if n == 0 or code == s["code"]:
                row.update(status="unchanged", code=s["code"], n_edits=0)
            elif parse(code)[1]:
                row.update(status="parse_error", reason="edited code does not parse")
            else:
                test = run_tests(t["prompt"], code, t["tests"])["status"]
                out = run_on_inputs(t["prompt"], code, name, calls)
                if test != s["test_status"]:
                    row.update(status="behaviour_changed", reason=f"tests: {s['test_status']} -> {test}")
                elif not same_outputs(original_out, out):
                    diff = [i for i in range(len(calls)) if out is None or original_out is None
                            or (original_out[i] != out[i] and "TIMEOUT" not in (original_out[i], out[i]))]
                    row.update(status="behaviour_changed",
                               reason=f"outputs differ on {len(diff)} input(s), e.g. "
                                      f"{refs[tid]['compared_inputs'][diff[0]] if diff else '?'}")
            results.append(row)
        return results

    print(f"Refactoring {len(samples)} samples x {len(VARIANTS)} variants and checking behaviour ...")
    with ThreadPoolExecutor(WORKERS) as pool:
        rows = [r for rs in pool.map(work, samples) for r in rs]
    with open(args.out, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")

    by = defaultdict(Counter)
    for r in rows:
        by[r["variant"]][r["status"]] += 1
    print(f"\n{'variant':14s} {'ok':>5s} {'unchanged':>10s} {'behaviour_changed':>18s} {'parse_error':>12s}")
    for v in VARIANTS:
        c = by[v]
        print(f"{v:14s} {c['ok']:5d} {c['unchanged']:10d} {c['behaviour_changed']:18d} {c['parse_error']:12d}")
    for r in rows:
        if r["status"] in ("behaviour_changed", "parse_error"):
            print(f"   {r['variant']:13s} {r['sample_id']}: {r['reason']}")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
