---
name: story-explainer
description: Turn any complex thing — an article, a GitHub issue or PR, a design doc, a chat thread, a tutorial, a paper, a codebase concept — into an animated, story-told explanation (boxes, arrows, beats, and UML-style sequence, state, component or flow diagrams where they fit) that gives a high-level understanding without telling everything. Use this whenever the user hands over a link, file or pasted text and says things like "explain this to me", "storytell it", "I don't get it", "make me understand", "I'm lost / overwhelmed / scared of this", "explain it like I'm new", "walk me through it so I can follow", or wants a presentation to explain a topic to a colleague. Also use it when they ask for "the big picture", "a mental model", or "enough to not be scared of it". Not for exhaustive summaries, reference docs or step-by-step tutorials.
---

# Story explainer

The promise: after the shortest film the job allows (section 1b), the viewer is no longer scared of the thing, is not overwhelmed, and
is curious enough to open the source and dig. That is a different job from summarising. A summary
tries to lose nothing. A story deliberately leaves most of it out and keeps the few parts a
person needs to build a mental model they can hang the rest on later.

The output is always the same: an animated story film of beats (boxes, arrows, a few words on
screen) with the story told in captions at the bottom and music underneath, in a video-style player
(see section 5; `assets/film-template.html` is the reference). The user watches; they do not read.
The reader to design for is a junior who joined today and will sit in the meeting where this is
shown. They should be able to follow it AND form an opinion at the end.

## 1. Read the source, all of it

Fetch the whole thing before deciding anything. Half-read sources produce confident wrong stories.

- A URL: the `web-fetch` agent or WebFetch. Follow one level of links only when the page itself is
  thin (an issue that says "see the design doc").
- A GitHub issue, PR or discussion: `gh issue view <n> --comments` / `gh pr view` (the comments
  often hold the real story: the pushback, the thing that was wrong the first time).
- A pasted thread, an email, a transcript: read it as given; the chronology is the story's spine.
- A file: Read it. A PDF: by pages.
- A concept in the user's codebase: explore the code first (an Explore agent for breadth), because
  the story must show how it works here, not how the textbook says it should.

Write raw notes to a scratch file as you go (actors, dates, numbers, names, the sentence where the
problem is stated, the sentence where the answer is stated). Never show these notes to the user.

## 1b. Weigh it, then ask only what is missing

A viewer's focus is limited, and they spend it fully only when something matters to them. Every
film spends that focus, so its length follows **what the user has to do with the thing**, never how big the source
is. A long noisy PR the user only needs to know about is a short film; a short dense RFC the user
must decide on is a longer one.

Pick one mode before writing a single beat:

| Mode | The user will… | Film | Ends on |
|------|----------------|------|---------|
| **Know** | not decide, build or own anything; just stop being lost | about 90 s, at most 6 beats, hard cap 120 s | the one line to carry away |
| **Decide** | choose between options, approve, or reject | 2–3 min | the options side by side and what each costs |
| **Build / own** | implement, maintain, or answer for it | a 90 s overview chapter that gives the whole shape on its own, then deep chapters (one per part) that can be skipped; up to the 300 s player limit, else two films | the shape, then the risk that stays |

Infer the mode from the source and the context, don't ask for it: a ticket assigned to the user or
"I have to build this" is Build/own; an RFC, a proposal, an option list, a PR to review is Decide;
a link shared out of curiosity, an article, "what is this" is Know. Only ask when two modes are
genuinely equally likely.

Then list what you are missing, and keep only the gaps whose answer would **change the film**
(which beats exist, what the end card says, which parts get depth). Typical real gaps: the
constraint a decision hinges on, which part the user will own, what the user already knows so you
can skip it. Not gaps: anything the source answers, style preferences (fixed by section 5),
audience (section 8 default).

Asking is friction, so the default is **zero questions**: put the mode and the one assumption that
matters in a single line, and build. Ask only when a guess would make the film **wrong** for the
user (the wrong decision framed, the wrong part deep-dived), not merely less tailored. Then ask
that one thing (two at most), with your best guess as the default so "yes" is a full answer
("You'll own the webhook side, not the dashboard. Right?"). Use AskUserQuestion. Never a
questionnaire; never a question you could answer by reading more.

## 2. Find the story before you find the pictures

Answer these in one line each. If you cannot, you have not understood the source yet; read again.

1. **Who wants what, and what hurts.** A person, a team, a system. The pain in plain words.
2. **How it works today.** The concrete mechanism, as it actually is, including the ugly part.
3. **The obvious first answer.** What anyone would try first. (Sources rarely say this; infer it.
   It makes the real answer land, because the viewer thought of it too.)
4. **The twist.** What you learn when you look closer: the hidden constraint, the second case,
   the thing that breaks the first answer.
5. **The shape of the real answer.** One picture. If you need two, you have two stories.
6. **Why it holds, and what it costs.** The reason it is right, and the trade-off nobody hides.
7. **Three doors.** Three precise places in the source where a curious viewer should go next
   (a section, a file, a comment, a figure). These go in your reply, not on screen.

If the source is an open question (a proposal, a debate), the "real answer" beat shows the options
side by side, named plainly, and the end card names the choice still to be made, as a statement
("two roads, one to pick"), never as a question. Never settle in the film what the source left open.

## 3. The budget

What makes a story land is what you leave out. Hold to this, or the viewer gets a lecture with arrows.

- **At most seven named things** across the whole film (components, people, concepts). Everything
  else is "the rest" or is not mentioned. Before you write a scene, list the seven and keep the list
  beside you; when a scene wants an eighth name, it gets a plain description instead ("the one who
  holds the pen", not "candidate"). Protocols and specs are where this slips, because every term
  feels load-bearing. It is not: the viewer will meet the rest in the source.
- **One metaphor**, chosen from the subject's own world, kept from first beat to last. A wiring mess
  is a patch panel; a queue is a kitchen pass; a cache is a corner shop; a consensus protocol is a
  committee that must agree before writing in the ledger. Pick what the subject's own people would
  say, never a generic "journey" or "puzzle pieces".
- **The mode sets the length (section 1b), the source never stretches it.** Five findings in a
  Know film are one beat ("five things break, one matters"), not five. Each beat is eight to
  sixteen seconds and has ONE subject and ONE thing that happens to it; if a beat needs two things
  to happen, split it, and if splitting breaks the mode's length, cut a beat instead. In a
  Build/own film the first chapter must stand alone: a viewer who stops at 90 s has the whole
  shape. The player's hard limit: a film over 300 seconds will not load; make two films.
- **New names arrive one at a time.** A beat may introduce at most one new named thing, and only
  when the beat is about it. The seven-things cap above is for a short film; a longer film earns
  more names, but never two in one beat and never one the story does not use again.
- **Words on screen are captions, not prose.** A title line of at most eight words, a tag of at most
  five. Real identifiers from the source are welcome, one or two per beat, in a mono face, because
  they are the handles the viewer will grep for later.
- **Plain words for judgments.** "remembers nothing", "fires twice", "nobody can see it all" beat
  "stateless", "duplicate emission", "lack of observability". The jargon can sit in a tag next to it.
- **No bullet slides.** If a beat is a list, draw the list as objects that arrive one by one.

## 4. The beat template

Use this arc by default; drop or merge beats to fit the mode, never pad to nine. A Know film is
usually knock, today, twist, shape, door. A Decide film keeps "first idea" and ends on the options.

| # | Role | What is on screen | Words |
|---|------|-------------------|-------|
| 1 | The knock | The actor arrives and asks for the thing. Title visible at frame 0. | title + one line of pain |
| 2 | Today | The current mechanism drawn honestly, the ugly part marked. | "today" + tags |
| 3 | First idea | The obvious fix, drawn as if it works. | "first idea" |
| 4 | Look closer | A sweep, a zoom, a count: the twist appears. | one number or one word |
| 5… | Findings | One finding per beat, as many beats as there are findings, each a concrete mechanism ending with what it breaks. | "what we found, one/two/…" |
| 8 | The shape | The real answer as one picture; the messy picture straightens into it. | the three moves / the rule |
| 9 | Why | Why it holds: at most three cards, one rising after another, nothing else on screen. | "why this one" |
| 10 | The door | An end card alone: the name of the thing and one line that states the takeaway (the rule, the shape, or the choice still open). Held three seconds or more. | the one line |

Beats 9 and 10 are separate on purpose: every time they were merged, the closing scene stacked
cards, an order strip and a closing line into one frame and became a slide. If the source has
an order of steps worth showing, it is its own beat too, before the why.

**The film never ends on a question.** No "questions?", no "ideas, holes?", no "what do you
think?" on the end card or anywhere in the last beat. The viewer is in a room where asking is
their call; a card that asks for it reads as a slide. End on the thing itself: its name and the
one line a viewer should carry out of the room. An open source ends on the choice stated, not asked.

The metaphor enters in beat 1 and is still on screen in beat 10. A metaphor that appears in the
middle is decoration; one that frames the knock and the door is how the viewer remembers the thing.

A worked example with every beat's actual on-screen content is in `references/worked-example.md`.
Read it once before your first film; it shows how little text a beat carries and how captions
carry the story.

## 4b. UML, in the film's own style

Engineers already read four or five diagram shapes without thinking. Use them when the beat's
mechanism is one of these, because a familiar shape costs the viewer nothing to decode:

| The beat shows | Draw | How it animates |
|----------------|------|-----------------|
| who talks to whom, in what order | a **sequence diagram**: lifelines for the actors, horizontal arrows top to bottom, a note box on a lifeline for what is stored or decided, an `alt` box for a branch | arrows draw one after another, top to bottom; the note pops when its arrow lands |
| what a thing can be, and how it moves between those | a **state diagram**: rounded states, labelled transitions, a filled dot for the start, a ringed dot for the end | the token moves along the transition that is being told; the other states stay dim |
| which parts exist and which depend on which | a **component diagram**: boxes with ports, cables between them, a dashed box for a boundary (a service, a process, a team) | parts rise in dependency order; the cable that the argument hinges on draws last and in the accent |
| a decision with branches | a **flow / activity diagram**: rounded steps, diamonds for the choice, labelled exits | the taken path lights, the untaken path stays grey |
| the shape of a record | a **class or record box**: a title bar and a field list, one field per line | fields appear one by one as the story names them |

**No text over text.** The fastest way to lose a viewer is a label sitting on another label, a
tag running into a box, or a line falling off the right edge. Before writing a scene, lay out its
zones on paper: the title band at the top, the diagram in the middle, captions under it, the
footer line at the bottom, and a reserved strip for any gauge or legend. Then keep to these:

- Estimate every tag's width before placing it: about 14 px per character for a 24 px mono
  face, 12 px at 20 px. A tag that would cross a box or the stage edge gets shorter words, a
  smaller face, or two lines (`white-space: normal` with a fixed width), never a prayer.
- Two elements that are on screen at the same time never share a rectangle. If a note must sit
  where an earlier tag was, fade the earlier one out first.
- A time band, a frame or any full-width element owns its rows: nothing else is placed inside
  its vertical range.
- Keep 8 px of air between any tag and the nearest box edge, and 16 px between stacked lines.
- When a reviewer reports an overlap, fix every sibling scene built the same way, not just the
  one they saw: the same layout mistake was almost certainly copied.

Rules that keep it a story and not a spec dump:

- One diagram per beat, and the beat is still about one thing: the arrow that is missing, the state
  nobody reaches, the dependency that goes the wrong way. Dim everything the point does not need.
- Draw it in the film's look (the same boxes, cables, fonts and colours), never as a pasted image
  or a different visual language. The viewer should not notice the beat "became a diagram".
- Labels are one to three words. Method names and field names are fine; sentences are not.
- Animate the reading order. A sequence diagram that appears whole is a slide; one whose arrows
  land in time with the story is a mechanism.
- A before/after pair (today's sequence, then tomorrow's) is the strongest use: same actors, same
  layout, one arrow changes. Use it whenever the source proposes a change.
- **Never draw two separate requests as one flow.** When the thing being explained spans a gap in
  time (a call that returns, then a webhook hours later; a job queued, then run; a message sent,
  then answered), the gap IS the mechanism. Show it: an activation bar on the lifeline that ends
  when the first request returns, a "time passes" band with a clock across every lifeline, then a
  second activation that starts cold. Whatever survives the gap (a database row, a queue, a file)
  gets its own lifeline, and it is the only thing left bright while time passes. A viewer who saw
  the send and the reply as one arrow will never understand why state has to be stored.

## 5. Render it

**Always the same format: a story film with captions and music**, built from
`assets/film-template.html`. That file is a finished, approved film (the Transformer story, 12
beats, 3:09); open it, keep its player, its look and its kit, and replace only the story. Do not
reach for a Motion type, a click-to-advance page, slides or a still page: the user asked for this
one format every time.

What the format is, so you keep it intact:

- **A 1920×1080 stage** scaled to the window, dark ground, one accent (blue) for "good" and the
  new way, one warning hue (orange) for "broken" and the old way, green for "understood", a mono
  face for identifiers.
- **The story is told by captions**: one short spoken-style sentence at a time in a band at the
  bottom of the stage (`#cc`), while the animation above acts it out. The captions ARE the
  narration, so write them like a person telling the story aloud ("Take the word 'bank'."), not
  like slide titles. Each beat also has a kicker + a title line (at most eight words) at the top.
- **Music, no voice.** A calm instrumental bed under the whole film, cut to the film's length
  with a fade in and a five-second fade out. Never add a voice-over unless the user asks for one.
  Use a CC BY track (Kevin MacLeod / incompetech.com tracks work; if the user has a local music
  library, pick from it) and put the credit line on the end card.
- **A real player** under the stage: play/pause, a draggable scrubber with one tick per chapter
  and a hover tip, −5 s / +5 s, previous/next chapter, Music on/off (M), captions on/off (C),
  fullscreen (F). Clicking the stage toggles play. The music track is the clock while it plays.
  A poster with a play button covers the first frame until the first play.
- **Every scene is `init(s)` + `render(t, c)`**, where `c` is the list of that beat's caption start
  times. Key every animation to a caption (`c[1] + 0.4`), never to a hard-coded second, so the
  picture moves when the words say it. `render` must be a pure function of `t`: the viewer scrubs.

The build, in order:

1. Write the story file, one line per beat: `<beat id>|<caption>/<caption>/…`
   (`references/transformer-story.txt` is the reference).
2. Copy `assets/film-template.html`, replace its scenes with yours (same ids as the story file),
   update `NAMES` (the chapter titles) and the `<title>`.
3. Run `python3 assets/build-film.py story.txt film.html <music.mp3> <out dir>`. It paces the
   captions for reading, writes `TIMING` and `LINES` into the film, and cuts `music.mp3`.
4. Look once: open the page headless (Playwright), click the scrubber to the last half second of
   every chapter, screenshot, tile the shots into a sheet and read it. Fix overlaps, then publish
   the page with `files: {"music.mp3": …}`.

Traps this format already hit, each fixed in the template; keep the fixes when you edit:

- An SVG path drawn with `style.visibility = 'visible'` shows through a hidden scene. Show and
  hide drawn cables with `display`, never `visibility`.
- Any element in the transport row that changes width (the chapter name) moves the scrubber
  under the pointer and seeks to the wrong time. Give it a fixed width.
- Hide the captions on the end card: they repeat its line and cover the music credit.
- The artifact host serves `.mp3`, `.wav`, `.ogg`, not `.m4a`.

Draw mechanisms: where data flows, which box talks to which, what changes between the before and
the after. A box labelled "cache" says less than the arrow that disappears when the cache is removed.

## 6. What you reply

The user asked to understand, not to read. Keep the reply to this:

1. One line and the link. If the artifact is private, say the audience cannot open it until shared.
   One more line at most on how to watch it (it plays with music and captions; the chapters are the beats).
2. **Three doors** — three lines, each a precise pointer into the source (section, file, comment,
   figure) and why it is worth opening.
3. **What this story skips** — one line, honest, so nobody mistakes the film for the whole truth.

No quiz after the film. If the user says "grill me" or "test me", ask three short questions on what
they need to act (the hinge of the decision, the part that breaks, the cost taken on); a question
they can't answer means the film missed that point, so fix the beat.

Under two hundred words in all. No beat list, no summary, no restating
the source. If the user asks for the beats, give them.

## 7. Honesty

The film will be shown to people who were not in this conversation. So:

- Every fact on screen comes from the source or from code you read. If you inferred the "first
  idea" or a motive, keep it generic enough to be true ("what anyone would try first").
- An open question stays open on screen, shown as the options it leaves, never asked as a question.
- A number that matters is exact (sixteen event kinds, three tries), or it is not shown.
- If the source itself is wrong somewhere and you can show it, that is a finding beat, worded as
  "the doc says X, the code does Y", not as blame.

## 8. Audience knob

Default audience: the user, watching alone, with the mode from section 1b. When the film is for a
meeting or a colleague, design for a junior who joined today instead. If the user names another ("for the CEO", "for the
on-call engineer", "for my mum"), keep the arc and change three things: which seven things are
named, which metaphor is native to them, and how technical the tags are. The budget does not grow.

For a junior, or anyone who "has no clue what this is about", four extra rules, because they are
where every expert explanation loses them:

- **Who's who comes first.** Beat 1 introduces the characters and what each one does, with a
  picture, before any problem is stated. A viewer who does not know what the system is cannot
  care what is wrong with it.
- **Plain words first, the real name under them.** Every concept arrives as something a person
  would say ("a sticky note the receptionist keeps"), and the code's name appears only after the
  picture, as a small tag: `in the code: subscription row`. Never the reverse. Never a term that
  has not had its picture yet.
- **Explain the one thing the idea stands on.** Most designs rest on one fact the expert forgot
  is not obvious (a request ends and the server forgets; a queue is read later by someone else;
  a cache can be stale). Give that fact its own beat, with a picture, before the idea that needs it.
- **Name the idea after showing it.** The word "subscription", "idempotency", "consensus"
  appears on the beat after the mechanism has been watched working, as the label on what the
  viewer already understands.
