# Workspace structure — reference

Detail for the SKILL.md section "Workspace structure is part of SI".
Method adapted from ICM (Interpretable Context Methodology,
Van Clief & McDermott, arXiv:2603.16021, MIT-licensed), built into
Selective Intelligence by owner order 2026-12-27. SI keeps its own
sequence and gates; this reference supplies the physical structure
those gates operate on.

## Forms — recipes over sequence, shelf, catalog

| Form | Built from | Reach for it when |
|---|---|---|
| Pipeline | a sequence | the same steps run again, a deliverable each run |
| Umbrella | one catalog over several pipelines, shared shelf at root | a portfolio of related pipelines |
| Record library | a shelf of records, one status line each | the unit accumulates: person, client, session, brush |
| Knowledge bundle | shelves of linked notes, often filled by a sequence from sources | the product is the knowledge itself |
| Context map | shelves linked by consumes/produces | the subject is an organization |
| System map | shelves of nouns and verbs plus an impact index, filled by a gated sequence | a tree later agents will edit; "what would a change hit" |

Forms nest and recurse. Each level keeps its own small catalog
that links down and stops. When no form fits, build from the
three primitives and name the recipe in the entry file.

## Build mode

1. Extract structure from dialogue. Ask, a few at a time: What is
   the repeating unit of work? Walk one run start to finish —
   where do you stop and check? What stays the same every run
   vs new every run? What does done look like — what artifact
   leaves? Who else touches this, and what must they find
   without asking? Their pauses become stage boundaries; their
   checks become check gates; their "always" becomes factory.
2. Pick the form.
3. Scaffold the smallest structure that carries the work.
   Three real stages beat seven imagined ones.
4. Write contracts: root catalog, root pipeline/schema contract,
   one contract per working folder, questionnaire if the factory
   needs per-user configuring. Inputs are exact paths, split
   working (this run) vs reference (every run).
5. Validate with the walk test.

## Restructure mode

1. Inventory before touching: tree, last touched, what refers
   to it. No delete or move in this pass.
2. Find the hidden form: the repeating unit, where work enters
   and leaves. Extract the pipeline/library/map that grew
   without a skeleton; do not replace it.
3. Classify every file: catalog, contract, factory, product, dead.
4. Find referrers before proposing a move: links inside, sibling
   paths, symlinks, and consumers outside the tree (other repos,
   configs, scheduled jobs, hardcoded paths). Apparent disuse is
   not proof. A file with a live referrer is held, or moved only
   with every referrer updated in the same change.
5. Propose before moving: target tree + migration map (old path,
   new path, role, referrers) for approval. This is a check in a
   method built on checks; honor it.
6. Migrate copy → verify parity (count and hash) → remove,
   leaving a link where anything referred to it. Check
   case-folded destination collisions first: on Windows/macOS,
   renaming to CONTEXT.md can silently overwrite context.md.
7. Validate with the walk test.

## Contract format

```markdown
# Stage NN — <name>

## Reads
- exact paths only, split working vs reference

## Does
One job, stated plainly.

## Writes
- output paths
- output/check.md

## Check
First line pass or fail: <why>. Who judges: person, script,
or small model. What evidence counts. A missing or failed
check in any earlier stage this stage depends on means this
stage writes fail: gate and stops.
```

## Catalog format

Under ~60 lines. Identity in one or two lines, a routing table
(task → path), and the laws that govern the whole tree in one
line each. No content, no history, no status. If a fact needs
more than a line, it lives on a shelf and the catalog links it.

## Guardrails

- Don't over-structure. Ladder: chat, then saved prompt or
  skill, then folders and one agent. Climb only when the rung
  below is genuinely automated and repeating.
- Let it harden: a step that is code names its command; a stage
  may keep examples/ with one real input and one good output.
  Fold a stage nobody edits, script a check that never fails,
  split a contract that keeps growing.
- Dead material causes drift, but this structure grants no
  deletion authority on its own. Delete only under the owner's
  explicit authorization: a standing owner rule (the owner's
  rule that proven duplicates are deleted 100%, with the last
  copy never deleted on that rule) or the owner's word for
  the case at hand. Anything outside that authorization is
  held, not deleted. Stale data is never presented as
  current. Never delete inside a live job's tree.
- Structure is not enforcement by itself. A check nobody runs
  and a gate nothing reads are decoration; wire the check into
  the route that actually ships, or say plainly that it is
  context, not a gate.
