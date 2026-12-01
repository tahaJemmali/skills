# Worked example: "The engine inside every LLM"

The reference film. Its page is `assets/film-template.html`; its story file is
`references/transformer-story.txt`. Copy the shape, not the subject.

Source: a blog post, "Transformer Architecture Explained Step by Step" (eight pipeline steps,
self-attention, multi-head, feed-forward, residuals, encoder vs decoder, positions). Audience: a
junior who asked three things: what does it do, how does it do it, and why is it THE step that made
LLMs possible. Metaphor: words seated at one table (the old way is a line passing a note). Twelve
beats, 3:09, captions + music, dark ground, blue for the Transformer, orange for the old way, green
for "understood".

Named things (seven): LLM, Transformer, next word, attention, layer, GPU, training. Everything else
in the article (tokens, embeddings, query/key/value, softmax, heads, residuals, norm, RoPE,
encoder/decoder) is left out of the film and named in the reply's "what this skips" line.

| # | Beat (s) | On screen | Captions (the story) |
|---|----------|-----------|----------------------|
| 1 | Who's who (15) | "your question" bubble → a big LLM box → "the answer" bubble. Inside the LLM, a small table of words fades in, tagged "the Transformer". | You ask → an LLM writes the answer → inside every one sits the same engine → it's called the Transformer. |
| 2 | Guess the next word (17) | "the cat sat on the" chips → into the Transformer box → bars: mat (long), floor, sofa, moon. "mat" flies into the sentence; a loop arrow back; more words pop; "× a few hundred". | One job: guess the next word → give it "the cat sat on the" → it guesses "mat" → add it, guess again → repeat a few hundred times. |
| 3 | Meaning from neighbours (20) | "bank" alone, tagged "water? money?". Then two rows: "…river bank" with an arc to river → "= the edge of the water"; "…money in the bank" with an arc to money → "= a place for your savings". | To guess well it must understand → take "bank" → next to river… → next to money… → meaning lives in the words around it. |
| 4 | Before: one at a time (18) | Ten chips in a line; a "note" box walks along them; the word "river" in the note fades as it travels; "“river” has faded". | Before, models read like a line passing a note → one word at a time → each adds and hands on → the start has faded. |
| 5 | First idea (9) | The "old reader" box grows; eight GPUs pop under it and light up. Drawn as if it works. | The obvious fix → a bigger model → more GPUs. |
| 6 | The GPUs wait (14) | word 1 → word 2 → … → word 499 → word 500 (orange, "can't start until 499 is done"). Eight GPUs: one green "working", seven dim "waiting". | But look closer → word 500 waits for 499 → the GPUs stand in a queue → one works, the rest wait. |
| 7 | One table, all at once (16) | The same ten chips leave the line and take seats around a table; every pair gets a faint line; then bank→river lights green: "bank = the edge of the water". | The Transformer's idea → one table, all at once → each looks at every other → "bank" looks at "river". |
| 8 | Attention, layer by layer (16) | "attention" named in a box AFTER beat 7 showed it. Four layer slabs; a "the words" pill rises through them; each slab's understanding bar is longer than the one below; "next word →" at the top. | This is called attention → again, layer after layer → each round a little better → the last word makes the guess. |
| 9 | Why it changed everything (16) | All ten words light at once; a 5×18 grid of GPUs turns green together, "thousands of GPUs, all busy"; a "bigger model" box grows beside a stack of pages, "huge amounts of text". | Why it changed everything → every word at the same time → work splits across thousands of GPUs → far bigger models, huge text. |
| 10 | The recipe for an LLM (19) | Transformer + a mountain of text + training (guess → check → adjust, a loop, "× billions"); then a big "GPT" with the T in blue, "T = Transformer". | The recipe → a Transformer → a mountain of text → training: guess, check, adjust → billions of times → the T in GPT. |
| 11 | Why it won (16) | Three cards rise one by one, nothing else: Trains fast / Far words don't fade / It grows. | Why did it win → three reasons, one per card. |
| 12 | The door (13) | "The Transformer" + "Every word looks at every word, all at once. That is what made LLMs possible." The table returns below with bank→river glowing; music credit. Captions hidden. | (the card says it) |

## Why these choices

- **The first attempt failed, and why matters.** It walked the article's eight pipeline steps in
  order, named about fifteen things (several per beat), and never answered "why does this matter
  for LLMs". The viewer said they still did not get it. A tour of components is a summary with
  arrows. The second film has seven names and is built around the viewer's three questions.
- **Who's who comes first** (beat 1): the viewer meets the LLM and the engine inside it before any
  mechanism. Without it, "the Transformer" is a word with no place to live.
- **The one fact it stands on gets its own beat** (beat 3, "bank"): meaning comes from neighbours.
  Every later beat leans on it, and "bank" comes back at beats 7 and 12 as the proof.
- **The first idea is drawn as if it works** (beat 5), then broken by looking closer (beat 6). The
  viewer thought "just add GPUs" too, so the queue lands.
- **Name after showing**: "attention" appears in beat 8, on the mechanism the viewer watched in 7.
- **The same ten words** travel from the line (beat 4) to the table (beat 7) to the GPU beat (9) to
  the end card (12). One running example, one metaphor, first beat to last.
- **Captions carry the story, music carries the mood.** The user rejected a synthetic voice-over;
  captions written like spoken sentences, paced for reading, did the job better.
- **Why (11) and the door (12) are separate**, and the film ends on a statement, never a question.
