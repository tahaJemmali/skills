# TLA+ patterns for modelling a hidden state machine

Just enough TLA+ for this job. Every pattern here was run through TLC 2.19 (TLA+ tools
v1.7.4). `examples/Order.tla` is a complete model that runs as is:
`scripts/tlc.sh examples/Order.tla`.

## The shape of a spec

```tla
------------------------------- MODULE Order -------------------------------
EXTENDS Naturals                      \* only if you use numbers; also FiniteSets, Sequences

CONSTANT ATOMIC                       \* a knob set in the .cfg file
VARIABLES paid, shipped, shipPc       \* everything that can change

vars == <<paid, shipped, shipPc>>

Init == paid = FALSE /\ shipped = FALSE /\ shipPc = "idle"

Pay ==                                \* an action: a guard, then the next values
    /\ ~paid                          \* guard: plain condition on the current values
    /\ paid' = TRUE                   \* primed name = the value after the step
    /\ UNCHANGED <<shipped, shipPc>>  \* every other variable must be mentioned

Next == Pay \/ Ship                   \* any one action can fire
Spec == Init /\ [][Next]_vars

NeverBoth == ~(shipped /\ refunded)   \* a rule: must hold in every reachable state
=============================================================================
```

The module name must match the file name. The first line needs at least four dashes on each
side, the last line at least four `=`.

Symbols: `/\` and, `\/` or, `~` not, `=>` implies, `#` not equal, `\in` is a member of,
`\A x \in S : P` for all, `\E x \in S : P` there is one. Comments are `\* to end of line`
or `(* block *)`.

## The config file

```
SPECIFICATION Spec
CONSTANT ATOMIC = FALSE
INVARIANT TypeOK
INVARIANT NeverBoth
```

One spec can have several `.cfg` files (the code as written, the code with the fix).
Constants can also be small sets: `CONSTANT Workers = {w1, w2}`.

## Patterns

**Keep the stored fields.** One variable per field, with the values the code stores. A
`TypeOK` invariant lists the allowed values of each and catches typos in the model:

```tla
TypeOK == paid \in BOOLEAN /\ shipPc \in {"idle", "checked", "done"}
```

**Read, then write (the race pattern).** When the code reads, decides and writes in separate
steps, the model does too. A "where am I" variable per actor holds the place between steps:

```tla
ShipCheck == /\ shipPc = "idle" /\ paid /\ ~refunded       \* reads and decides
             /\ shipPc' = "checked"
             /\ UNCHANGED <<paid, shipped, refunded, refundPc>>

ShipWrite == /\ shipPc = "checked"                         \* writes what it decided earlier
             /\ shipped' = TRUE /\ shipPc' = "done"
             /\ UNCHANGED <<paid, refunded, refundPc>>
```

**Check and write in one step (the usual fix).** One conditional update, a compare-and-set,
or a transaction that locks the row: guard and write live in the same action.

**Several records or several workers.** Make the variable a function over a small set:

```tla
CONSTANT Orders                                   \* cfg: CONSTANT Orders = {o1, o2}
Init == status = [o \in Orders |-> "new"]
Pay(o) == /\ status[o] = "new"
          /\ status' = [status EXCEPT ![o] = "paid"]
Next == \E o \in Orders : Pay(o) \/ Ship(o)
```

**Outside events.** Each is one more action: a webhook delivered twice is an action with no
"already handled" guard; a timeout is an action enabled whenever the timer is set; a crash
between two writes is the second write simply never happening (add an action that moves the
actor to "crashed", or let the model stop there and see what the deadlock check says).

**Bounded counters.** Cap them in the guard, or the state space never ends:
`Retry == retries < 2 /\ retries' = retries + 1 /\ ...`

**Final states.** TLC reports a deadlock when no action can fire. Declare the states that
are allowed to be final with a do-nothing action, so only the unintended ones are reported:

```tla
Finished == (shipped \/ refunded) /\ UNCHANGED vars
```

To switch the deadlock check off instead, pass `-deadlock` to the script.

## Reading the output

- `Invariant NeverBoth is violated.` followed by `State 1: <Initial predicate>`,
  `State 2: <Pay line ...>` and so on: the action names in angle brackets are the steps,
  in order, and the values under each are the record after that step. It is the shortest
  path to the bad state.
- `Deadlock reached.` followed by states: the last one is where the record is stuck.
- `Model checking completed. No error has been found.` with a line like
  `12 states generated, 9 distinct states found`: nothing breaks the rules. Check the
  distinct count is not suspiciously small.
- `Semantic errors`, `Unknown operator` or `Parsing or semantic analysis failed`: the spec
  is wrong. Usual causes: a variable missing from an `UNCHANGED`, a module name that does not
  match the file, a constant not set in the `.cfg`.

## Going further

- Learn TLA+ (Hillel Wayne): https://learntla.com
- The TLA+ home page (Leslie Lamport): https://lamport.azurewebsites.net/tla/tla.html
- PlusCal, a pseudocode front end that compiles to TLA+, is easier for long step-by-step
  processes. This skill uses plain TLA+ so a spec is one file and one command.
