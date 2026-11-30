---
name: hidden-state-machines
description: Find the state machines a codebase never drew (status fields, boolean flags, nullable timestamps written from several places), map their states and transitions with file:line evidence, model each one in TLA+, run the TLC model checker to find the order of events that reaches a state nobody meant, then confirm every finding against the real code. Use when the user says "find hidden state machines", "implicit state machines", "model check this", "TLA this", "what states can X be in", "can this ever be both A and B", or wants race conditions, stuck records or impossible status combinations hunted in a feature, a folder or a whole repo. Not for style review, and not for general bug hunting with no state in it.
---

# Hidden state machines

Most code has state machines nobody drew. A record carries a status, two booleans and a
nullable timestamp; five functions in four files write them; the machine they form together
lives in nobody's head. Its bugs are the field combinations nobody meant and the orders of
events nobody tried, which is exactly what tests miss, because tests walk the roads someone
thought of.

This skill draws the map, writes it down as a small TLA+ model, and lets a model checker
(TLC) walk every road. It ends with findings that are confirmed in the code, never with a
raw checker trace.

**Credit.** The idea is Tobi Lütke's: ask an AI to find the implicit state machines in a
codebase, map their states and transitions, and build a TLA+ model to find bugs
([podcast, at 42:37](https://youtu.be/w0oOxs0WKNk?t=2557)). Anton Zolotov
([@azolotov](https://x.com/azolotov)) had the idea of turning that into an agent skill and
reported 10+ bugs found with his
([post](https://x.com/azolotov/status/2125273542568853615),
[how he made it](https://x.com/azolotov/status/2126953962800857287)). He did not publish his
skill; this one is written from scratch from that description.

## The one rule

**The checker checks the model, not the code.** A trace is a lead. It becomes a finding only
after step 6 ties every step of it to real lines and shows nothing in the code forbids that
order. A clean run is not proof either: it says the model, at the sizes you gave it, cannot
break the rules you wrote.

## 1. Scope

Work on what the user pointed at (a feature, a folder, a record type). If they pointed at a
whole repo, survey first (step 2), rank the candidates, and model the top one to three.
Say which candidates you left out. Do not ask the user to pick unless two candidates are
equally strong and far apart in the code.

Rank a candidate higher when it has: more than one writer, writers that can run at the same
time (request + job, two workers, webhook + user), money or something irreversible behind a
state (a charge, a shipment, an email, a deletion), or guards that differ between writers.

## 2. Hunt

Look for state that is stored, written from more than one place, and read in guards:

- a `status`, `state`, `phase`, `stage`, `step` or `mode` field; an enum or string union
- two or more booleans on one record (`isActive`, `isPaid`, `locked`, `archived`)
- nullable timestamps and ids used as flags (`deletedAt`, `paidAt`, `assignedTo`, `lockedBy`)
- counters that gate behaviour (`retries`, `attempts`, `version`)
- leases, locks and anything with an expiry
- guards on those fields repeated in several files (`if (x.status !== 'open') return`)
- writers outside the request path: jobs, crons, queue consumers, webhooks, retries, timeouts
- client-side machines: `loading` / `error` / `data` flags, wizard steps, connection lifecycle

For each candidate collect, with `file:line`: the record, the fields that carry state, every
place that writes them, every guard that reads them, and who can trigger each writer.

## 3. Map

For each machine you will model, write down:

- **States.** Every combination of field values the code treats as a named situation.
  Then count the combinations the fields allow. The gap is the first list of suspects.
- **Transitions.** One row per code path: from, trigger, guard as coded, what it writes,
  `file:line`, and **whether the check and the write are one step**. One conditional update
  or one locked transaction is one step. Read, decide, then write is two, and something else
  can run in between.
- **Actors.** Who triggers each transition, and which of them can run at the same time.
- **Outside events.** A webhook that arrives late or twice, a timeout, a retry, a crash
  between two writes.
- **Rules.** What must never be true ("never shipped and refunded") and which states are
  allowed to be final. Mark each rule `stated` (a comment, a validation, a test, a doc says
  so) or `inferred` (you think so). Inferred rules are questions for the user, not facts.

Draw it as a Mermaid `stateDiagram-v2`. The cheap findings show up here, before any model:
combinations with no name, states with no exit, transitions with no guard, two writers of
the same transition with different guards. Report those even if the checker adds nothing.

## 4. Model

Write one `.tla` and one `.cfg` per machine, in a scratch folder, not in the user's repo
(offer to keep them, for example under `docs/models/`, at the end). Patterns and syntax that
are known to run are in `references/tla-patterns.md`. `examples/Order.tla` is a complete
model to copy the shape from: with `Order.cfg` TLC finds a race in six steps, with
`OrderFixed.cfg` it finds nothing.

- **Keep the fields as the code stores them.** Three booleans stay three variables. Folding
  them into one tidy enum deletes the unmeant combinations, and those are the bugs.
- **One action per code path**, named after the function, with the guard as coded, not as
  intended.
- **Split read from write** wherever the code does. Give each concurrent actor its own
  "where am I" variable. This is what lets the checker find races.
- **Model the outside events** from step 3 as actions.
- **Stay small.** One or two records, two actors, retries capped at two. Almost every
  interleaving bug shows at that size, and the run takes seconds.
- **Rules are invariants.** Add a `TypeOK` invariant too; it catches a wrong model early.
- **Say which states are final** with a stuttering action, so TLC's deadlock check reports
  only records that are stuck where they should not be.
- Safety only by default. "It eventually finishes" needs fairness assumptions and is easy to
  get wrong; add it only when the user asks about stuck or starved work.

## 5. Check

```
scripts/tlc.sh path/to/Machine.tla            # uses Machine.cfg next to it
scripts/tlc.sh path/to/Machine.tla Other.cfg  # another config for the same spec
```

The script downloads the TLA+ tools once and needs Java 11+. If Java is missing, say so and
ask before installing anything.

Read the result:

- **Invariant violated**: the numbered states are the shortest path to the bad state. Keep it.
- **Deadlock**: a record is stuck in a state you did not declare final. Keep it.
- **No error**: before believing it, prove the model can fail. Look at the count of distinct
  states (a handful means the guards block everything), then break one guard on purpose and
  re-run: the rule must fail. A model that cannot fail has checked nothing.
- **Parse or semantic error**: fix the spec. That is your mistake, not a finding.

## 6. Confirm in the code

For each trace, go step by step: which line does this, and can the next step really happen
right after it? Look for what the model left out: a transaction, a row lock, a unique index,
a conditional update, a single-consumer queue, an idempotency key. Then label it:

- **Confirmed**: every step maps to code and nothing forbids the order. Best evidence is a
  failing test that replays the trace; write one when the project has tests for that layer.
- **Plausible**: you cannot rule it out, and say what would settle it.
- **Model artefact**: the code prevents it. Put that protection in the model and re-run;
  do not report it.

For a confirmed finding, model the fix before proposing it: change the action, re-run, and
show that the rule now holds. Do not change the user's code unless they asked for fixes.

## 7. Report

Lead with what was found, one line per finding, worst first. Then, per machine:

1. The diagram and the state table, with the unmeant combinations marked.
2. Each finding: the rule it breaks, the steps in plain words ("a refund and a shipment both
   read `paid` before either writes"), the `file:line` of each step, its label from step 6,
   and the fix you checked.
3. What the model left out (sizes, events not modelled, rules that are only inferred) and
   the candidates you did not model.

No TLA+ in the report unless the user asks; they want the bug, not the notation. Offer once
to keep the specs in the repo so the next change to the machine can be re-checked.
