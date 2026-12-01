#!/usr/bin/env python3
"""Walk a TLC state graph and report where a user journey breaks.

    walk.py graph.dot [--spec Journey.tla]

graph.dot is what TLC writes with `-dump dot,actionlabels` (journey.sh does that for you).
The action names in the spec say who acts:

    U_    the user
    S_    the system on its own (a handler, a job that is sure to run)
    O_    someone else who has to choose to act (an admin, support, a third party)
    X_    something going wrong (a crash, a lost push, a timeout, an item pulled)
    End_  an honest end: the promise was kept, or the user was told it will not be

It answers three questions TLC cannot answer by itself:

    1. No way out   From which states can no honest end be reached any more, and which
                    step was the point of no return?
    2. Waiting      From which states does reaching an honest end need someone else (O_)?
    3. Sanity       Is an honest end reachable at all, and did every action fire?

Exit code: 0 = no state without a way out, 1 = at least one, 2 = could not read the graph.
"""
import argparse
import collections
import heapq
import re
import sys

KINDS = ("U_", "S_", "O_", "X_", "End_")
NODE = re.compile(r'^(-?\d+) \[label="(.*)"(,style = filled)?\];?\s*$')
EDGE = re.compile(r'^(-?\d+) -> (-?\d+) \[label="((?:[^"\\]|\\.)*)"')


def unescape(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s):
            out.append("\n" if s[i + 1] == "n" else s[i + 1])
            i += 2
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


def parse_state(label):
    """'/\\ a = 1\n/\\ b = "x"' -> {'a': '1', 'b': 'x'}"""
    state, last = collections.OrderedDict(), None
    for line in unescape(label).split("\n"):
        line = line.strip()
        if line.startswith("/\\"):
            line = line[2:].strip()
        if " = " in line and re.match(r"^\w+ = ", line):
            name, value = line.split(" = ", 1)
            state[name] = value.strip().strip('"') if value.count('"') == 2 else value.strip()
            last = name
        elif last:
            state[last] += " " + line
    return state


def kind(label):
    for k in KINDS:
        if label.startswith(k):
            return k
    return "?"


def load(path):
    nodes, inits, edges = {}, [], []
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = EDGE.match(line)
            if m:
                edges.append((m.group(1), m.group(2), unescape(m.group(3))))
                continue
            m = NODE.match(line)
            if m:
                nodes[m.group(1)] = parse_state(m.group(2))
                if m.group(3):
                    inits.append(m.group(1))
    return nodes, inits, edges


def backward(targets, edges, kinds):
    """Every state that can reach a target using only edges of these kinds."""
    into = collections.defaultdict(list)
    for s, t, l in edges:
        if s != t and kind(l) in kinds:
            into[t].append(s)
    seen, todo = set(targets), list(targets)
    while todo:
        for s in into[todo.pop()]:
            if s not in seen:
                seen.add(s)
                todo.append(s)
    return seen


def shortest_paths(inits, edges):
    """The most ordinary road to every state: fewest things going wrong first, then fewest steps.
    A road with a failure in it that is not needed makes a finding look rarer than it is."""
    out = collections.defaultdict(list)
    for s, t, l in edges:
        if s != t:
            out[s].append((t, l))
    best = {i: (0, 0) for i in inits}
    parent = {i: None for i in inits}
    heap = [(0, 0, i) for i in inits]
    heapq.heapify(heap)
    while heap:
        wrong, steps, s = heapq.heappop(heap)
        if (wrong, steps) > best[s]:
            continue
        for t, l in out[s]:
            cost = (wrong + (kind(l) == "X_"), steps + 1)
            if t not in best or cost < best[t]:
                best[t] = cost
                parent[t] = (s, l)
                heapq.heappush(heap, (cost[0], cost[1], t))
    return parent


def wrongs(steps):
    n = sum(1 for _, l, _ in steps if kind(l) == "X_")
    return "nothing has to go wrong" if n == 0 else f"needs {n} thing{'s' if n > 1 else ''} to go wrong"


def road_cost(steps):
    return (sum(1 for _, l, _ in steps if kind(l) == "X_"), len(steps))


def path_to(node, parent):
    steps = []
    while parent.get(node):
        prev, label = parent[node]
        steps.append((prev, label, node))
        node = prev
    return list(reversed(steps))


def diff(a, b):
    changed = [f"{k}: {a.get(k)} -> {v}" for k, v in b.items() if a.get(k) != v]
    return ", ".join(changed) if changed else "(nothing changes)"


def show_state(state):
    return ", ".join(f"{k} = {v}" for k, v in state.items())


def print_trace(steps, nodes, mark=None):
    width = max((len(l) for _, l, _ in steps), default=0)
    for i, (s, l, t) in enumerate(steps, 1):
        tail = f"   <- {mark}" if mark and i == len(steps) else ""
        print(f"      {i}. {l.ljust(width)}  {diff(nodes[s], nodes[t])}{tail}")


def moves_from(node, edges):
    real, idle = set(), set()
    for s, t, l in edges:
        if s == node and kind(l) == "U_":
            (idle if s == t else real).add(l)
    return sorted(real), sorted(idle - real)


def declared_order(spec):
    """Variable names in the order the spec declares them, so states read the way it was written."""
    try:
        text = re.sub(r"\\\*.*", "", open(spec, encoding="utf-8").read())
    except (OSError, TypeError):
        return []
    m = re.search(r"^VARIABLES?\b(.*?)(?=^\s*$|^\w+\s*==)", text, re.M | re.S)
    return re.findall(r"\w+", m.group(1)) if m else []


def reorder(state, order):
    if not order:
        return state
    return collections.OrderedDict(sorted(state.items(),
                                          key=lambda kv: order.index(kv[0]) if kv[0] in order else len(order)))


def declared_actions(spec):
    try:
        text = open(spec, encoding="utf-8").read()
    except OSError:
        return set()
    return set(re.findall(r"^((?:U_|S_|O_|X_|End_)\w+)(?:\([^)]*\))?\s*==", text, re.M))


def print_rule_trace(log, order=()):
    """Turn TLC's raw trace for a broken rule into the same short steps as the roads."""
    rule, steps, cur = None, [], None
    for line in open(log, encoding="utf-8"):
        m = re.match(r"^Error: Invariant (\w+) is violated", line)
        if m:
            rule = m.group(1)
        m = re.match(r"^State \d+: <(\w+)", line)
        if m:
            cur = [m.group(1), []]
            steps.append(cur)
        elif cur is not None and line.startswith("/\\"):
            cur[1].append(line.rstrip("\n"))
        elif cur is not None and re.match(r"^\w+ = ", line):
            cur[1].append(line.rstrip("\n"))
        elif not line.strip():
            cur = None
    if not rule or not steps:
        return False
    states = [reorder(parse_state("\n".join(lines).replace("\\", "\\\\").replace('"', '\\"')), order)
              for _, lines in steps]
    print(f"  BROKEN RULE: {rule}")
    width = max(len(name) for name, _ in steps[1:]) if len(steps) > 1 else 0
    for i in range(1, len(steps)):
        tail = "   <- the rule breaks here" if i == len(steps) - 1 else ""
        print(f"      {i}. {steps[i][0].ljust(width)}  {diff(states[i - 1], states[i])}{tail}")
    print(f"      left in: {show_state(states[-1])}")
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("graph", nargs="?")
    ap.add_argument("--spec", help="the .tla file, to list actions that never fired")
    ap.add_argument("--rule-trace", metavar="TLC_LOG", help="print the broken rule in a TLC log as short steps")
    args = ap.parse_args()
    if args.rule_trace:
        return 0 if print_rule_trace(args.rule_trace, declared_order(args.spec)) else 2
    if not args.graph:
        ap.error("graph.dot is required")

    nodes, inits, edges = load(args.graph)
    order = declared_order(args.spec)
    nodes = {n: reorder(st, order) for n, st in nodes.items()}
    if not nodes or not inits:
        print(f"walk.py: no states found in {args.graph}", file=sys.stderr)
        return 2

    labels = {l for _, _, l in edges}
    ends = {s for s, t, l in edges if s == t and kind(l) == "End_"}
    can_end = backward(ends, edges, ("U_", "S_", "O_"))
    can_end_alone = backward(ends, edges, ("U_", "S_"))
    broken = set(nodes) - can_end
    waiting = can_end - can_end_alone
    parent = shortest_paths(inits, edges)

    print(f"{len(nodes)} states, {len(edges)} steps, {len(ends)} honest end state(s).")

    # ---- sanity -------------------------------------------------------------
    notes = []
    if not ends:
        notes.append("No honest end is reachable at all. Either no End_ action is in Next, "
                     "its condition can never be true, or the journey really never completes.")
    unknown = sorted(l for l in labels if kind(l) == "?")
    if unknown:
        notes.append("Actions with no U_/S_/O_/X_/End_ prefix are ignored as ways out: " + ", ".join(unknown))
    if args.spec:
        never = sorted(declared_actions(args.spec) - labels)
        if never:
            notes.append("Declared but never fired (a guard that is never true, or missing from Next): "
                         + ", ".join(never))
    if len(nodes) < 6:
        notes.append("Very few states. A model this small has probably left out what goes wrong.")
    print("\nSANITY")
    for n in notes:
        print(f"  ! {n}")
    if not notes:
        print("  ok: an honest end is reachable and every declared action fired.")

    # ---- 1. no way out ------------------------------------------------------
    print("\nNO WAY OUT (no honest end can be reached any more)")
    if not broken:
        print("  none: from every reachable state an honest end can still be reached.")
    else:
        print(f"  {len(broken)} of {len(nodes)} states. Points of no return, most ordinary road first:")
        entries = collections.defaultdict(list)
        for i in inits:
            if i in broken:
                entries["(the start)"].append((None, i))
        for s, t, l in edges:
            if s in can_end and t in broken:
                entries[l].append((s, t))
        def road(label, pair):
            s, t = pair
            return (path_to(s, parent) + [(s, label, t)]) if s else []

        ranked = []
        for label, pairs in entries.items():
            best = min(pairs, key=lambda p: road_cost(road(label, p)))
            ranked.append((road_cost(road(label, best)), label, best, len(pairs)))
        for _, label, (s, t), count in sorted(ranked):
            steps = road(label, (s, t))
            print(f"\n  * {label}   ({wrongs(steps)}; {count} place(s) in the graph)")
            print_trace(steps, nodes, mark="point of no return")
            print(f"      left in: {show_state(nodes[t])}")
            real, idle = moves_from(t, edges)
            if real:
                print(f"      the user can still do: {', '.join(real)} (none of it leads to an end)")
            if idle:
                print(f"      taps that change nothing: {', '.join(idle)}")
            if not real and not idle:
                print("      the user has no move at all: a dead end")

    # ---- 2. waiting on someone else ----------------------------------------
    print("\nWAITING ON SOMEONE ELSE (an honest end needs an O_ step)")
    if not waiting:
        print("  none: the user and the system can always finish on their own.")
    else:
        exits = collections.Counter(l for s, t, l in edges
                                    if s in waiting and t in can_end and s != t and kind(l) == "O_")
        print(f"  {len(waiting)} of {len(nodes)} states. The only ways forward: "
              + ", ".join(f"{l} ({n})" for l, n in exits.most_common()))
        if any(i in waiting for i in inits):
            print("  It is so from the first step, so this is the design. Check that the user is")
            print("  told they are waiting, and what happens if that someone never acts.")
        entries = collections.defaultdict(list)
        for s, t, l in edges:
            if s in can_end_alone and t in waiting:
                entries[l].append((s, t))
        ranked = []
        for label, pairs in entries.items():
            s, t = min(pairs, key=lambda p: road_cost(path_to(p[0], parent) + [(p[0], label, p[1])]))
            steps = path_to(s, parent) + [(s, label, t)]
            ranked.append((road_cost(steps), label, steps, t, len(pairs)))
        for _, label, steps, t, count in sorted(ranked):
            print(f"\n  * after {label} the user can no longer finish alone   ({wrongs(steps)}; {count} place(s))")
            print_trace(steps, nodes, mark="now needs someone else")
            print(f"      left in: {show_state(nodes[t])}")

    return 1 if broken or not ends else 0


if __name__ == "__main__":
    sys.exit(main())
