# TLA+ patterns for modelling a promise

Just enough TLA+ for this job. Every pattern here was run through TLC 2.19 (TLA+ tools
v1.7.4). `examples/BookRequest.tla` is a complete model that runs as is:
`scripts/journey.sh examples/BookRequest.tla` finds a lost push, a withdrawn item and a
broken rule; with `examples/BookRequestFixed.cfg` it finds nothing.

## The shape of a journey spec

```tla
---------------------------- MODULE BookRequest ----------------------------
CONSTANT FIXED                         \* a knob set in the .cfg: the code as is, or with the fix

VARIABLES req,                         \* what the server stores
          sees                         \* what the user is shown

vars == <<req, sees>>

Init == req = "none" /\ sees = "nothing"

U_Ask == /\ req = "none"               \* guard: a condition on the current values
         /\ req' = "open"              \* primed name = the value after the step
         /\ sees' = "waiting"          \* every variable is either primed or in UNCHANGED

End_Kept == req = "arrived" /\ sees = "ready" /\ UNCHANGED vars    \* an honest end

Next == U_Ask \/ End_Kept              \* any one action can fire
Spec == Init /\ [][Next]_vars

NoLie == sees = "ready" => req = "arrived"     \* a rule: holds in every reachable state
=============================================================================
```

The module name must match the file name. The first line needs at least four dashes on each
side, the last line at least four `=`.

Symbols: `/\` and, `\/` or, `~` not, `=>` implies, `#` not equal, `\in` is a member of,
`\A x \in S : P` for all, `\E x \in S : P` there is one, `IF a THEN b ELSE c`. Comments are
`\* to end of line` or `(* block *)`. Add `EXTENDS Naturals` only if you use numbers.

The config (the script runs each `INVARIANT` on its own, then once more with none of them
to walk the roads):

```
SPECIFICATION Spec
CONSTANT FIXED = FALSE
INVARIANT TypeOK
INVARIANT NoLie
```

## Who acts: the five prefixes

The graph walk reads the action names. The names must be the ones listed in `Next`.

| prefix | who | counts as a way to an honest end? |
|---|---|---|
| `U_` | the user taps, types, opens, comes back | yes |
| `S_` | the system on its own: a handler, a job that is sure to run | yes |
| `O_` | someone else who has to choose to act: an admin, support, a partner | yes, and it is reported as "waiting on someone else" |
| `X_` | something going wrong | no. Nobody plans on a failure to get them home |
| `End_` | an honest end, written as a stuttering action | it is the target |

If a step is the system doing its job but it can also fail, write both: `S_SendPush` and
`X_PushLost` with the same guard. The checker picks either, which is exactly the point.

A parametrised action keeps its name in the graph: `\E i \in Items : U_Open(i)` shows up as
`U_Open`.

## Patterns

**Two truths.** One variable for what is stored, one for what the user is shown, with the
values the code and the screens use. The user's variable changes only in actions that really
put something in front of them: a screen that loads, a push that arrives, a refresh.

**One "view" helper.** Most refresh actions do the same thing: turn the stored state into
what the list or the screen would show. Write it once and reuse it, so a filter is in one
place:

```tla
View(r) == IF r = "open" THEN "waiting"
           ELSE IF r = "arrived" THEN "ready"
           ELSE IF r = "declined" THEN "sorry" ELSE "nothing"

U_OpenMyRequests == req # "none" /\ sees' = View(req) /\ UNCHANGED req
```

Nested `IF` is used throughout because it is known to run here; `CASE` was not tested.

**The screen that loads with a filter.** The most common break. The refresh action copies
the stored truth into the user's view *only for the states the query returns*:

```tla
U_OpenMyRequests ==
    /\ req # "none"
    /\ sees' = IF req = "open" THEN "waiting" ELSE sees     \* the query filters on open
    /\ UNCHANGED req
```

**A client copy that goes stale.** Model the cache as its own variable. It is written when
fetched and read by the screen; nothing else touches it. The actions that change the server
leave it `UNCHANGED`. If the code refreshes on resume or on pull, that is one more `U_`
action; if it does not, do not add one.

```tla
VARIABLES item, cached                \* item: "live" | "pulled"; cached: "none" | "live"
S_LoadRecommendations == item = "live" /\ cached' = "live" /\ UNCHANGED item
X_ItemPulled          == item = "live" /\ item' = "pulled" /\ UNCHANGED cached
U_TapCard             == cached = "live" /\ screen' = IF item = "live" THEN "item" ELSE "error"
                         /\ UNCHANGED <<item, cached>>
```

**A notification sent once.** `S_Notify` and `X_PushLost` share a guard and both flip the
same "already sent" flag. If there is a second road to the news (an inbox, a badge, a list
that shows the new state), model it as a `U_` action; if there is none, the walk will say so.

**The call that succeeds on the server and fails on the phone.** Split it in two: the server
writes (`S_`), then either the answer arrives (`S_`, updates what the user sees) or it does
not (`X_`, the user sees an error while the row exists). Then ask what a retry does: a
second row, an error "already exists", or the right thing.

```tla
S_ServerCreates == /\ call = "sent" /\ row' = "open" /\ call' = "written" /\ UNCHANGED sees
S_AnswerArrives == /\ call = "written" /\ call' = "idle" /\ sees' = "waiting" /\ UNCHANGED row
X_AnswerLost    == /\ call = "written" /\ call' = "idle" /\ sees' = "error"   /\ UNCHANGED row
```

**The app is killed part-way.** Keep the part of client state that survives (what is saved
to disk or to the server) apart from the part that does not (what lives in memory).
`X_AppKilled` resets the second and leaves the first; `U_Reopen` decides the first screen
from what survived, with the routing guard as coded.

**More than one way in.** A push tap, a deep link and a cold start are separate `U_` actions
that land on the same screen with different things loaded. Each sets only what that entry
really loads.

**Someone else must act.** `O_AdminAccepts`, `O_SupportRefunds`. The walk reports every
state that needs one. Two rules worth writing next to it: the user sees a waiting status
while they wait (`req = "open" => sees = "waiting"`), and something ends the wait when
nobody acts. If the code has an expiry job, that is an `S_` action and the wait is no longer
only someone else's; if it has none, do not invent one.

**Something limited is spent.** Model the balance as a small number (`EXTENDS Naturals`,
start at 1) and the result as its own variable. The rule is `spent => (delivered \/ told)`,
and the honest ends require the balance and the result to agree.

**Bounded counters.** Cap retries in the guard or the graph never ends:
`U_Retry == tries < 2 /\ tries' = tries + 1 /\ ...`

**A button that is shown must work.** The walk only asks whether *some* end can be reached,
so it stays quiet about an "Approve" that fails every time while "Decline" still works.
Give the step a variable that records why it can no longer succeed, and a rule:

```tla
\* approve debits under a key that can only be used once
U_Approve == /\ req = "quoted" /\ ~feeRow
             /\ req' = "accepted" /\ feeRow' = TRUE /\ UNCHANGED sees
QuoteCanBeApproved == (sees = "quote" /\ req = "quoted") => ~feeRow
```

**Lag is not a lie.** After `X_AnswerLost` the row has moved and the screen has not. That is
one harmless step if a refresh fixes it, so do not write `sees` must always match `req`.
Write rules for what must never be *shown* ("ready" for something gone, "refunded" with no
refund) and let the walk judge whether the lag can be recovered from.

**Repairs nobody is asked to make.** An admin could fix the balance by hand; support could
reopen the row. If nothing in the product prompts it, leave it out. Modelled as `O_`, it
turns a stranded user into "waiting on someone else" and hides the finding. The same goes
for a detour the user could take but nothing points to (the thing is sold on another tab):
leave it out as a way out, and say so in the report.

**A failure read as a value.** The client turns a failed call into a default. Model the
client's copy as its own variable and let the `X_` action write the default into it:

```tla
S_PriceLoads     == screen = "item" /\ shownPrice' = price /\ screen' = "checkout" /\ UNCHANGED <<price, paid>>
X_PriceReadFails == screen = "item" /\ shownPrice' = 0     /\ screen' = "checkout" /\ UNCHANGED <<price, paid>>
NoSilentCharge   == paid => shownPrice = price
```

**Told once.** An end that reads only the current screen forgets: "was told it is gone,
then went back" looks like a dead end. When being told is what makes the end honest, keep
it in a variable that is never cleared (`told' = "gone"`) and write the end on that.

**A sheet with a true price and a working choice is an end.** Standing on a paywall or a
price sheet that says what it costs, with a way to pay and a way to leave, is "told". Write
an `End_` for it; otherwise every user who has not yet decided counts as stuck.

**Honest ends.** Stuttering actions whose condition names both truths. "Declined and told"
is an honest end; "declined" alone is not. The user walking away themselves (cancel,
decline, discard) is an honest end too: without an `End_` for it the walk reports every
cancelled journey as having no way out. If a journey can honestly end in several ways,
write one `End_` per way so the report shows which were reached.

```tla
End_Kept == req = "arrived"  /\ sees = "ready" /\ UNCHANGED vars
End_Told == req = "declined" /\ sees = "sorry" /\ UNCHANGED vars
```

## Reading the output

- `holds: TypeOK` / `BROKEN RULE: NoLie` then numbered steps: the shortest road to a state
  that breaks the rule, with what each step changed. Every rule in the config is reported,
  and the roads are checked either way.
- `NO WAY OUT`: each `*` is one point of no return. The steps before it are the most
  ordinary road there (fewest things going wrong, then fewest steps), and the line says
  whether anything had to go wrong at all. `left in` is the state the user sits in. Several points of no return with the
  same last step are counted in `place(s) in the graph`.
- `WAITING ON SOMEONE ELSE`: the `O_` steps that are the only ways forward, and any step
  after which the user could no longer finish alone.
- `SANITY`: `ok` when an end is reachable and every action fired. `No honest end is reachable at all` almost always means an `End_` action is
  missing from `Next` or names a value the model never produces. `Declared but never fired`
  means a guard is never true: either the model is wrong or the code path is dead.
- `the spec did not run`: a parse or semantic error. Usual causes: a variable missing from
  an `UNCHANGED`, a module name that does not match the file, a constant not set in the
  `.cfg`, a string compared with a value outside `TypeOK`.

## Going further

- Learn TLA+ (Hillel Wayne): https://learntla.com
- "Always can still reach" is a branching-time question (CTL's AG EF), which TLC's temporal
  checker does not express; that is why the walk is a separate script. "It eventually
  finishes" (liveness under fairness) is a different and stronger claim: it needs
  assumptions about who is guaranteed to act, and it is easy to get wrong. Add it only when
  the user asks whether something is *sure* to finish, not whether it *can*.
