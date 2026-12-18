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
- Do not write "today" for the state of the code or the project. Write "now", or write the date:
  "as the code is now", not "as the code is today". The word is fine when it means the day itself.
- Write words in full, not as abbreviations: "for example" not "e.g.", "that is" not "i.e.",
  "Product Owner" not "PO".
- Some technical abbreviations are allowed. Readers know them better than the full words, so do not
  spell them out:
  - Names: ID, UUID, URL, URI, API, SDK, CLI, UI, UX, OS, IP, DNS.
  - Sizes and units: KB, MB, GB, TB, ms.
  - Hardware: CPU, GPU, RAM.
  - Formats: JSON, XML, YAML, CSV, HTML, CSS, SQL, PDF.
  - Protocols: HTTP, HTTPS, SSH, TLS, TCP, JWT.
  - Development: CI, PR, MR, MDC.
  - Write "the ID of the user", "a size of 10MB" and "the Apple SDK". Write any abbreviation that is
    not on this list in full.

## Complete sentences

Do not drop the subject or verb. Write "This is natural to do when X", not "Natural to do when X";
"It is reversible", not "Reversible". A docstring sentence about the function itself may open with
the verb, as docstrings always have: "Returns the contract", not "It returns the contract".

## Example

Too terse: "Cache invalidated on write. Reads stale otherwise. Fixed."

Better: "The cache was not cleared when a record was saved, so later reads could return the old
value. The fix clears the cache entry on every write, which means reads now always see the latest
data."

## Comments

Code comments follow stricter limits than prose, because they sit next to the code and are read
many times. The rules above about connected sentences still apply, but a comment stays short.

- A comment or docstring on a function or type says **what** it does — its purpose or contract — in
  its own terms. Not how it is implemented, and not why a caller uses it.
- Open a function's docstring with a verb that says what it does, and name the thing it acts on.
  "Runs the renewals for contracts whose next period is due", not "One renewal run." A bare noun
  phrase leaves the reader to guess the verb, and a filler verb such as "performs" or "executes"
  only pads it.
- Keep the description inward: describe the thing itself, not how callers or other systems use it.
  The docstring of a function that loads a user says what it returns; it does not describe the
  sign-up flow that calls it.
- A caller's reasoning belongs in a comment at the call site, not on the shared function it calls.
- Comment only complex logic and complex technical decisions or issues. The test is whether the
  reader could work it out from the code alone: why an old API version refuses a request, or a
  date calculation whose result is not obvious, earns a line. A restatement of the next line does
  not.
- Keep a comment to one line where you can, two at most. Reasoning that needs a paragraph belongs
  in the README or the ticket, not above the code.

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
