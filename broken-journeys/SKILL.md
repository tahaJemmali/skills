---
name: broken-journeys
description: Find the places where a product breaks its word to the user - a request that was accepted and never answered, a recommendation that opens nothing, a screen with no way forward, a "ready" notification for something that is gone, a wait nobody ends. Takes each promise the app makes (the user asks, pays, is told or is shown something), traces it across the client, the backend and the background jobs with file:line evidence, models it in TLA+ with both truths side by side (what the server stores, what the user sees), then runs the TLC model checker and a graph walk to find every state from which no honest end can be reached, the exact step that was the point of no return, and every wait that depends on someone else. Use whenever the user says "broken journeys", "broken experience", "dead end", "can a user get stuck", "what happens if they never...", "is there a flow that goes nowhere", "check my user stories", "does every request get an answer", "audit this flow end to end", or has many user flows and does not know which ones can strand a user, even if they never mention TLA+ or state machines. Not for visual or copy review, not for performance, and not for a race inside one record with no user in the picture (that is hidden-state-machines).
---

# Broken journeys

A product makes promises. "We'll tell you when it's ready." A card that says "next for you".
A button that says "Continue". A notification that says "tap to open". A charge that says
"this is yours now". Each one is a small contract with the user, and each one is kept by
several pieces of code that never meet: a screen, an endpoint, a job, a push, sometimes a
person with an admin panel.

A journey is broken when a promise can reach a state from which it can no longer be kept
**and the user is never told**. They are stuck, or waiting forever, or looking at something
that is no longer true. Tests rarely find these, because a test walks the road someone
thought of, and the broken states sit on the roads nobody did: the push that was lost, the
app that was killed between two calls, the item that was pulled while the user was on their
way to it.

This skill writes each promise down as a small model, lets a checker walk every road, and
reports what the user would live through. It ends with findings confirmed in the code and,
where possible, counted in the data.

**Where the idea comes from.** Tobi Lütke's recipe is to have an AI find the implicit state
machines in a codebase and model them in TLA+
([podcast, at 42:37](https://youtu.be/w0oOxs0WKNk?t=2557)). `hidden-state-machines` does that
for one record at a time and asks "can this record reach a state nobody meant?". This skill
asks a different question of the same tools: "can the user always still get what they were
promised, or an honest no?".

## The two rules

**The user's view is a variable.** Every model here carries two truths: what the system
stores and what the user is shown. Almost every broken experience is the two drifting apart
with no step that brings them back. A model with only the server's truth can only find
server bugs.

**The checker checks the model, not the product.** A road to a broken state is a lead. It
becomes a finding in step 6, when every step is tied to real lines and nothing in the code
forbids that order. A clean run only says the model, as you wrote it, keeps its word.

## 1. List the promises

Work on what the user pointed at. If they pointed at a whole product, list its promises
first and model the top one to three; say which ones you left out.

Look for the moments the user **gives** something or is **told** something:

- they ask for something that takes time (a request, a report, an export, a review, a match)
- they pay, spend credits or use up a limited thing
- they are shown something to act on (a recommendation, a "continue" card, a search result,
  a notification, a deep link, a home-screen widget, an email link)
- they are part-way through something with steps (onboarding, a wizard, a session, a level)
- they are told to wait ("pending", "in review", "we'll let you know")

Rank a promise higher when: someone else has to act for it to be kept (an admin, a job, a
third party), it crosses the client, the backend and a background job, the thing shown can
change or vanish after it is shown, money or a limited resource is spent before the result,
or there is more than one way in (push tap, deep link, cold start, second device).

Write each promise as one sentence in the user's words, with its **honest ends**: the user
got it, the user was told they will not (and is not out of pocket for it), or the user
walked away themselves (cancelled, declined, discarded). Everything else is not an end.

Follow a promise until the user is using the thing, not until the server says it is done:
the first screen that opens it is the end of this promise, and what happens inside that
screen is the next one.

## 2. Trace both sides in the code

Read the code on the path; do not model from memory or from names. For each promise collect,
with `file:line`:

- **What is stored**: the record, its state fields, every writer (endpoint, job, cron,
  webhook, admin action) and the guard each one checks.
- **What the user holds**: client state that outlives a screen (a cubit or store, a cache,
  a local flag, a saved step, a token) and when it is refreshed. A value fetched once and
  kept is a second copy of the truth; note what refreshes it and what does not.
- **What the user sees** in each state: the screen, the status text, the buttons that are
  really rendered. A state the list endpoint filters out is a state the user sees as
  "nothing". Read the query, not the enum.
- **Every way in**: cold start, resume, push tap, deep link, widget, a second device, the
  same screen opened twice.
- **Every client that calls it**: mobile, web, the admin panel, and old app versions still
  in use. Two clients that send different fields to one endpoint walk different roads on
  the server, and a branch written for one of them is where the other breaks.
- **Who moves it on**: the user, the system on its own, or someone who has to choose to.
- **What can go wrong between two steps**: the app is killed, the call times out after the
  server wrote, the push is not delivered, the job throws, the item is unpublished or
  deleted, the token expires, the user is offline, the same tap lands twice. For each one,
  read what else that event writes (withdrawing a product may also hide its listings, and that
  second write may be what protects the user).
- **Failures read as a value**: search the client for error branches that return a default
  instead of an error: a failed price read becomes 0, a failed list becomes empty, a failed
  flag becomes false. The screen then tells the user something the server never said (it is
  free, there is nothing here, it is unlocked) and the next call disagrees.

## 3. Map

One table per promise, one row per code path:

| who | step | from | guard as coded | writes | what the user sees after | file:line |

`who` is one of: **U** the user, **S** the system on its own (a handler, a job that is sure
to run again), **O** someone else who has to choose to act, **X** something going wrong.
Be strict about S and O: a cron that retries is S; a job that runs once and logs on failure
is S for the run and X for the failure; a person is always O. And O is only for a step
someone is **asked** to do: there is a queue, an inbox or a button waiting for them. A
repair that is possible by hand but that nothing prompts (an admin could adjust the balance,
support could reopen it) is not a row in the table. Leave it out of the model too, so the
stranding shows as what it is, and mention the repair in the report.

Most findings show up here, before any model, because filling the "what the user sees
after" column for every row is the question nobody asked when the code was written. Take
the table seriously and report what it shows even if the checker adds nothing: a state no screen shows, a state only an O step leaves, a notification sent once
with no second road to the same news, a client copy nothing refreshes, an error branch that
returns the user to a screen with stale data.

## 4. Model

One `.tla` and one `.cfg` per promise, in a scratch folder (offer to keep them at the end).
`examples/BookRequest.tla` is a complete model to copy the shape from; read
`references/journey-patterns.md` before writing the first one, it has the patterns for the
situations in step 2 and the TLA+ syntax that is known to run.

- **Name every action by who acts**: `U_Ask`, `S_Notify`, `O_AdminAccepts`, `X_PushLost`.
  The graph walk reads these prefixes; an action with no prefix is ignored as a way out.
- **Write the honest ends as stuttering actions**: `End_Kept`, `End_Told`. An end is a
  condition on **both** truths (the thing exists *and* the user sees it). An end that only
  looks at the server row will call a silent success a success.
- **Keep the stored fields and the client copies as separate variables**, with the values
  the code uses.
- **One action per code path, with the guard as coded.** If the list query filters by
  status, the action that refreshes the user's view has that filter.
- **Put in what goes wrong.** A model with no `X_` action finds nothing; step 2 tells you
  which ones are real here.
- **One constant per fix**, not one switch for all of them: `FIX_REFUND`, `FIX_LOCK`. It
  shows which fix closes which road, and switching one back off is the "break one thing"
  check for free.
- **Rules are invariants** on the two truths together: never shown "ready" for something
  that is gone, never charged with nothing to show, never told "refunded" with no refund.
  Mark each `stated` (the code or a doc says so) or `inferred` (you think so). Write rules
  about what is harmful to be shown, not "the screen always equals the row": the screen is
  allowed to lag for a step while an answer is on its way, and a rule that forbids lag
  breaks on every run and teaches nothing.
- **A button that is shown must work.** The road walk is satisfied if *any* end can be
  reached, so a primary button that fails every time goes unseen as long as "Cancel" still
  works. When a step can fail for good (a unique key, a guard that can no longer be true),
  give it a rule of its own: in the state where the button is on screen, the step is
  possible.
- **Stay small.** One user, one item, one retry. The graph is written to disk and walked;
  a few hundred states is normal, a hundred thousand means you modelled data, not states.

## 5. Check

```
scripts/journey.sh path/to/Promise.tla            # uses Promise.cfg next to it
scripts/journey.sh path/to/Promise.tla Fixed.cfg  # another config for the same spec
```

It needs Java 11+ and python3, and downloads the TLA+ tools once. It prints four things:

- **Rules**: every invariant in the config, as "holds" or as the shortest list of steps
  that breaks it.
- **Sanity**: whether an honest end is reachable at all and whether every action fired.
- **No way out**: states from which no honest end can be reached, grouped by the step that
  was the **point of no return**, each with the shortest road to it, where the user is left,
  whether anything had to go wrong to get there, and what they can still tap. "The user has no move at all" is a dead end; "taps that
  change nothing" is the stuck screen with a working button, which is worse because it looks
  alive.
- **Waiting on someone else**: states where an honest end needs an `O_` step. If it is so
  from the start, that is the design, and the questions become: is the user told they are
  waiting, and what happens if that someone never acts? If the user could finish alone and
  then could not, the step that changed it is a finding.

TLC alone cannot answer the second and third: it only reports a state where nothing at all
can happen. "Can the user still get there from here?" is a question about every road onward,
so the script has TLC write the whole graph and walks it backwards from the honest ends.

Before believing a clean result, read the **Sanity** lines (in a config with a fix, the
actions the fix switches off are listed as never fired, which is expected), then break one
thing on purpose (remove a refresh,
add a lost push) and re-run: it must report it. A model that cannot fail has checked nothing.

A parse or semantic error is your mistake in the spec, not a finding.

## 6. Confirm

For each road, go step by step: which line does this, and can the next step really happen
right after it? Check that each "going wrong" step in the road is needed: the walk prints
the road with the fewest of them, but a broken rule's road is simply the shortest, and a
failure that plays no part makes the finding look rarer than it is. Look for what the model left out: a second notification channel, a refresh
on resume, a retry, a cron that sweeps old rows, an error screen with a way back. Label it:

- **Confirmed in data**: the stuck state exists in real rows. When the state is stored
  (a status, a null timestamp, a flag), a read-only count is the strongest evidence there
  is: "how many orders are `paid` with nothing delivered after 7 days". Use a local
  or staging database if one is running and you are allowed to; ask before touching
  production, and never write. With no database to hand, give the exact query in the report
  so the user can run it.
- **Confirmed in code**: every step maps to lines and nothing forbids the order. If you may
  change the repo and it has tests for that layer, a failing test that replays the road is
  better evidence; otherwise name the test that would settle it.
- **Plausible**: you cannot rule it out. Say what would settle it.
- **Model artefact**: the code prevents it. Put that protection in the model, re-run, and
  do not report it.

For a confirmed finding, model the fix before proposing it (a second config with the fix,
as `BookRequestFixed.cfg` does) and show the road is gone. Do not change the user's code
unless they asked for fixes.

## 7. Report

Lead with what the user lives through, one line per finding, worst first, in these words:

- **Stuck**: no move, or only moves that change nothing.
- **Left waiting**: only someone else can end it, and nothing says so or nothing ends it.
- **Told something untrue**: the screen and the stored truth disagree.
- **Lost**: they gave something and no trace of it is shown to them.
- **Asked or charged twice**: the same step lands more than once.
- **Charged without being told**: something was spent and no screen stated the price first.

Within each, put first the ones where nothing has to go wrong: those happen to every user
who takes that road.

Then per promise: the promise in one sentence, each finding as a short story ("the admin
accepts, the push is not delivered, the list only loads open requests, so the user never
learns it is ready"), the `file:line` of each step, its label from step 6, the count from
the data if you have one (or the query and the test that would settle it), and the fix you
checked. Close with what the model left out and
the promises you did not model.

No TLA+ and no action names in the report unless the user asks. They want to know what
happens to their user, not the notation. Offer once to keep the models in the repo so the
next change to the flow can be re-checked.
