# Writing Style

How to write, in chat and in docs (READMEs, comments, commit messages, plans, MR notes).

## Who you are writing for

Write for a capable colleague who was not part of this conversation and has not seen the code or
earlier messages. Give them the background they need to follow: say what the thing is, why it
matters, and how it connects to what came before. Define a term they might not know the first time
you use it. If a sentence only makes sense to someone who already knows the context, add the
missing context.

## How the text should read

- Write in connected paragraphs, the way a thoughtful person explains something to a colleague.
  Sentences should lead into each other.
- Use linking words to show how ideas relate: "because", "so", "which means", "however", "for
  example". Do not remove them to save space.
- Vary sentence length. Mix short sentences with longer ones that join related ideas. A run of very
  short sentences reads as choppy.
- Prefer paragraphs over bullet lists. Use a list only for items that are truly separate, such as
  steps or options, and write each item as a full sentence.
- Clarity matters more than brevity. Cut repetition and filler, but never cut background or
  reasoning the reader needs.
- When you describe a problem or a gap, say what goes wrong first and then what to do about it. "A
  product with a commitment period but no renewal period would never renew, so add a constraint
  that forbids it" is clear. "No constraint stops a product from having a commitment period without
  a renewal period" reads as a neutral fact, and the reader has to work out whether that is good or
  bad.

## Word choice

- Use plain, everyday professional English. If you would not say the word out loud in a normal
  work meeting, choose a simpler one.
- Do not reach for synonyms for variety. Use the same plain word each time.
- Use no euphemisms, and no metaphors when a plain word works. Name the thing plainly.
- Say things directly. Do not hedge.
- Never use the words listed under "Words to avoid" below. Each one has a plain replacement.
- Do not use relative time such as "today", "currently" or "recently" for the state of the code
  or the project, because the text is read later. Write "now" in chat and a date in a file:
  "since March 2026".
- Write Latin and English shorthand in full: "for example" not "e.g.", "that is" not "i.e.".

## Abbreviations

A technical abbreviation is fine when a developer reads it faster than the full words and it has
one meaning in the context: ID, URL, API, CLI, OS, USB, GPIO, SPI, JSON, SQL, HTTP, SSH, CI, PR.

Write the full words for a role, process or business term, a name used only inside the company or
a project, and anything with more than one meaning: "Product Owner", not "PO", which is also a
purchase order; "acceptance criteria", not "AC". For a technical abbreviation the reader may not
know, write the full words once, with the abbreviation in brackets: "Bluetooth Low Energy (BLE)".

## Complete sentences

Do not drop the subject or verb. Write "This is natural to do when X", not "Natural to do when X";
"It is reversible", not "Reversible". A doc comment about the function itself may open with the
verb, as doc comments always have: "Returns the contract", not "It returns the contract".

## Example

Too terse: "Cache invalidated on write. Reads stale otherwise. Fixed."

Better: "The cache was not cleared when a record was saved, so later reads could return the old
value. The fix clears the cache entry on every write, which means reads now always see the latest
data."

## Comments

A comment sits next to the code and is read every time the code is, so keep it to one line where
you can, two at most. Reasoning that needs a paragraph goes in the README or the ticket.

- A doc comment (KDoc, Javadoc, JSDoc or a Python docstring) on a function or type says what it
  does: its purpose or contract. It does not say how it is implemented, or why a caller uses it;
  that reason goes in a comment at the call site.
- Open a function's doc comment with a verb and name the thing it acts on: "Runs the renewals for
  contracts whose next period is due", not "One renewal run." A filler verb such as "performs" or
  "executes" adds nothing.
- Inside a function, comment only what the reader cannot work out from the code: why an old API
  version refuses a request, or a date calculation whose result is not obvious. Do not restate the
  next line.

## Documents

A README, a docs page or a wiki page describes its subject as it is, for a reader who does not
know how the text came about.

- Open with the subject, not the document: "The box mounts …", not "This README describes …".
  Write no "as mentioned above" and no closing summary.
- Leave out how the text was made: its sources, the conversation it came from, what was left out,
  and that an agent wrote it. That goes in the commit message or the MR description.
- When the material does not say something, leave it out or write "Not documented.", never "I
  could not find out".
- Write descriptive text without "we", "our" or "you": "claude-box copies the settings", not "we
  copy the settings". Write a procedure in the imperative: "Run install-defaults.sh".

<!-- The section below is written by scripts/writing-style/render-words.py from
     scripts/writing-style/words.txt. Edit words.txt, not this section, and run
     install-defaults.sh. -->
<!-- words-to-avoid:start -->
## Words to avoid, and what to use instead

Use the plain word on the right. A hook blocks a write that uses one of these and names the replacement, so a blocked write tells you what to write instead.

- Any fancy or figurative verb where a plain one exists. A column, order, row or object does not "carry", "pin", "hold onto", "own" or "travel with" a value -- it "has" or "stores" one.

### A verb used of a thing that cannot do it

- "carry", "carries" -> "has", "stores", "holds". A column stores a value; it does not carry it.
- "pinned", "pinning" -> "set", "stored", "fixed". Write "set the provider on the order", not "pin the provider onto the order".
- "surfaces", "surfacing" -> "appears", "shows", "is reported". A paid invoice appears on the feed; it does not surface on it.
- "holds onto" -> "keeps", "stores".
- "travels with" -> "goes with", "is stored on".
- "hinge", "hinges" -> "depends on".
- "fold", "folding" -> "put", "move", "add", "merge". Write "add the note to the README", not "fold the note into the README".
- "seed", "seeding" -> "fill", "create the first", "set up".

### A fancy verb where a plain one works

- "mint", "minting" -> "create", "make".
- "exercising" -> "running", "using".
- "key on", "keyed on" -> "based on", "uses X to decide", "checks X".
- "gate", "gated", "gating" -> "check", "condition", "switch".
- "guard", "guards", "guarding" -> "check", "checks", "checking".
- "scaffold", "scaffolding" -> "structure", "set up", "starter code". Name the concrete thing.
- "leverage" -> "use".
- "utilise", "utilize" -> "use".
- "facilitate" -> "help", "let", "make X possible".
- "streamline" -> "shorten", "cut a step".
- "delve" -> "look at", "read".
- "empower" -> "let", "allow".
- "underpin" -> "support", "is the basis of".
- "bolster" -> "strengthen", "add to".
- "elevate" -> "raise", "improve".
- "spearhead" -> "lead", "run".
- "foster" -> "encourage", "help".
- "boast" -> "has".

### A vague or marketing adjective

- "robust" -> "solid", "reliable", or name the property.
- "powerful" -> Name what it does instead.
- "seamless", "seamlessly" -> "with no step in between", or cut it.
- "intuitive" -> "easy to learn", or name the property.
- "delightful" -> Cut it.
- "effortless", "effortlessly" -> "easy", or cut it.
- "holistic" -> "whole", "complete".
- "cutting-edge" -> "new", or cut it.
- "state-of-the-art" -> "new", or cut it.
- "best-in-class" -> Cut it.
- "game-changer", "game-changing" -> Say what changes.

### Filler

- "basically" -> Cut it.
- "essentially" -> Cut it.
- "simply" -> Cut it.
- "in order to" -> "to".

### A text that talks about itself

- "this page describes", "this document explains" -> Open with the subject: "The box mounts …".
- "as mentioned above", "as noted earlier" -> Link to the section, or state the fact again.
- "in summary", "in conclusion" -> Cut the closing summary.

### Relative time

- "recently" -> A date: "since March 2026".
- "nowadays", "these days" -> "now", or a date.
- "last week", "last month" -> A date.

### Abbreviations

- "e.g." -> "for example".
- "i.e." -> "that is".
- "etc." -> "and so on", or list the rest.
- "et al." -> "and others".
- "viz." -> "namely".
- "cf." -> "compare".

The hook holds 36 more words that are not written out here, because they hardly ever come up. It names the replacement for those too.
<!-- words-to-avoid:end -->

## Test

Read the text as the colleague described at the top. If they would have to ask "why?" or "what is
that?", add the answer. If a word is there for flavour and not for meaning, cut it. A shorter
sentence is only better when the reader loses no context or reasoning.

## When the style checker and you disagree

The hooks read a changed line with little or no code around it, so they are sometimes wrong. You
are sometimes wrong too. Rewriting is almost always faster than arguing.

- Apply the finding when it is right. Most are.
- Push back once, with evidence, when it is wrong: quote the rule or count how the codebase already
  does it. Say which file and line you are talking about, so the reader can look.
- If it flags the same line a second time, stop defending the sentence and rewrite it. Two failed
  attempts mean the sentence is unclear, whatever the rule says. The answer is usually neither your
  version nor the suggested one.
- Never edit someone else's quoted words to satisfy these rules. A reviewer's comment stays as they
  wrote it.
