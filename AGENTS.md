# Working rules

These rules apply to people and to AI agents.

## Start here

1. Read `README.md`, then `notes/entropy-method.md` in full, including the gaps and the
   section "Next steps, in order of value".
2. Read `notes/problem-and-literature.md` and `notes/referee-reports.md`.
3. Read Krapivin and Shi, [ePrint 2026/2419](https://eprint.iacr.org/2026/2419), at least
   Sections 1, 2.1 and 4. It is the construction that any small-block result must face.

## Honesty

- State the status of every claim: formal proof, human-checked proof, AI-refereed proof,
  sketch, or conjecture. Do not upgrade a status without the evidence.
- The problem is open. Do not write that statistical ORAM needs `log² N` probes. The
  results here hold for a class of constructions in a restricted model.
- State the model with every bound: indivisible records or not, what the client may hold,
  what the adversary sees, perfect or statistical security.
- If you find an error or a gap, report it in an issue and mark the claim in the note. Do
  not quietly weaken a statement to make it true.
- Read a source before you cite it. Do not write a title, author or theorem number from
  memory. If you must use a recalled fact, mark it as recalled.
- Say what you did not check.

## Mathematics

- Put new results and failed attempts in `notes/`. A failed attempt with a clear obstacle
  is useful.
- Keep the notation of the note: `N` keys, `c` records in the hand, `κ(c)`, `t̄` average
  probes, `n_λ` roles at level `λ`, `W_λ` window, `V` view, `L(ρ)` location of a record.
- Do not change a hypothesis of Theorem 1 or Theorem 1′ in place. Add a new statement and
  say how it differs.
- Before you claim a lower bound for a class, test it against the known constructions:
  a tree ORAM with a client-side position map, the trivial linear scan, a client that can
  hold everything, a scheme with a private random function, and Krapivin–Shi with large
  blocks. A bound that contradicts one of them is wrong.
- A new proof needs an independent referee pass before its status becomes "AI-refereed".
  Give the referee the text, not your conclusion. Add the report to
  `notes/referee-reports.md`.

## Check scripts

- Put scripts in `checks/`. Use fixed random seeds, or take the seed as an argument.
- Say in the docstring what is claimed and what a failure looks like.
- A script that finds no violation is evidence, not a proof. Say which of the two a claim
  rests on.

## Sources

- Do not commit copies of papers. Link to them.
- The IACR ePrint server blocks automated downloads of PDFs. Its abstract pages can be
  read. Ask a person for the PDF when you need the body.

## Pull requests

Keep each pull request to one topic. Say what changed, why, and how you checked it.
Disclose AI use.
