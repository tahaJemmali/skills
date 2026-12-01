# Skills

A collection of Claude Code skills — reusable slash-command prompts that extend Claude's capabilities within a project.

## Attribution

Three skills in this repo — **grill-me**, **write-a-prd**, and **prd-to-plan** — are derived from work by **[Matt Pocock](https://skills.sh/mattpocock)**, used with his blessing. The originals can be found at https://skills.sh/mattpocock. These have been adapted for use with the Claude Code skills specification.

**hidden-state-machines** implements an idea from **Tobi Lütke**: ask an AI to find the implicit state machines in a codebase, map their states and transitions, and build a TLA+ model to find bugs ([podcast, at 42:37](https://youtu.be/w0oOxs0WKNk?t=2557)). **[Anton Zolotov](https://x.com/azolotov)** had the idea of turning it into an agent skill and [shared how](https://x.com/azolotov/status/2126953962800857287) after [reporting 10+ bugs found](https://x.com/azolotov/status/2125273542568853615). He did not publish his skill, so this one is written from scratch from his description. **broken-journeys** applies the same tools to a different question: can the user always still get what they were promised, or an honest no?

## Skills

| Skill | Description |
|---|---|
| [grill-me](grill-me/SKILL.md) | Interview the user relentlessly about a plan or design until reaching shared understanding. _(Based on Matt Pocock's skill.)_ |
| [write-a-prd](write-a-prd/SKILL.md) | Create a PRD through user interview, codebase exploration, and module design. _(Based on Matt Pocock's skill.)_ |
| [prd-to-plan](prd-to-plan/SKILL.md) | Turn a PRD into a multi-phase implementation plan using tracer-bullet vertical slices. _(Based on Matt Pocock's skill.)_ |
| [reality-check](reality-check/SKILL.md) | Activate a brutally honest, skeptical architectural partner that stress-tests ideas and assumptions. |
| [review-changes](review-changes/SKILL.md) | Review the latest changes against the project's documented guidelines. |
| [repo-doc-maintainer](repo-doc-maintainer/SKILL.md) | Review recent changes and decide whether project-level documentation needs a high-level update. |
| [ship-check](ship-check/SKILL.md) | Run the standard post-change validation flow (review-changes + repo-doc-maintainer) before final handoff. |
| [story-explainer](story-explainer/SKILL.md) | Turn an article, issue, thread or codebase concept into an animated story film (beats, boxes, arrows, UML where it fits) told in captions over music, in a video-style player, that gives the big picture without telling everything. |
| [hidden-state-machines](hidden-state-machines/SKILL.md) | Find the state machines a codebase never drew, model each in TLA+, let the TLC model checker walk every order of events, and confirm each finding in the code. _(Idea by Tobi Lütke, skill idea by Anton Zolotov.)_ |
| [broken-journeys](broken-journeys/SKILL.md) | Find where a product breaks its word to the user (a request never answered, a "ready" link that opens nothing, a charge with no price shown): trace each promise across client, backend and jobs, model what is stored and what the user sees in TLA+, and walk every road to an honest end. |

## Structure

```
<skill-name>/
  SKILL.md   ← the skill definition
```

Each skill lives in its own directory at repo root and contains a single `SKILL.md` file with YAML frontmatter (`name`, `description`) followed by the skill prompt body. Some skills also ship `references/` (read on demand), `assets/` (templates), `scripts/` and `examples/`.

## Usage

Install skills into your project via the Claude Code skills system or by copying the relevant `SKILL.md` into your project's skills directory.
