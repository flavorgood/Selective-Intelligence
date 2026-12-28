# Changelog

All notable behavior changes to Selective Intelligence are recorded here.

## Unreleased

## 1.0.9 - 2026-12-28

- Fix the PR #79 review defects: the staged-file write in `apply_worker_artifact` now goes only through the policy guard (the unguarded second `stage.write_bytes()` after `guarded_write_text()` is removed, with a negative changed-stage symlink control in the transaction tests), and the workspace-structure reference now states deletion happens only under the owner's explicit authorization instead of as a blanket rule.
- Build workspace structure into SI (owner order 2026-12-27): folder structure as agent architecture, adapted from ICM (Van Clief & McDermott, arXiv:2603.16021, MIT) — sequence/shelf/catalog, contract per folder, factory apart from product, check gate per step, load-only-needed, one home per fact, status on disk, walk test, restructure with migration-map approval. Core stays lean; detail in references/workspace-structure.md.

## 1.0.8 - 2026-10-16

- Apply standing SI adoption before every task, including explicit maintenance of SI itself.
- Resolve current authoritative source owners before retrieval; preserve the seven-level authority order.
- Distinguish INTENT, IMPLEMENTED, PROVED, PUSHED, INTEGRATED, DEPLOYED, and LIVE VERIFIED.
- Continue the active objective through its required completion condition; repair interpretation, routing, and verification defects in one canonical behavior across clients.
- Generate the strict-guide bootstrap from the core and add fresh-context behavioral cases. Local release text does not prove publication, installation, or model behavior.
- Adopt the canonical execution flow in the core loop: understand > verify > object > verify > object > put it out. Objection is a discrete stage, run twice; nothing ships before the second objection pass.
- Enter the step-1 definition verbatim — step 1 is understanding and verifying understanding of intent, and every single fault or error means step 1 failed — and make verified understanding the default before every edit; remove the statement that the intent checkpoint is not the default.

## 1.0.7 - 2026-09-04

- Finish the usage, silent decision-integrity, and durable-progress update.
- Preserve unrelated staged and unstaged changes during checkpoint commits; verify remote revisions and retain honest failure receipts.
- Handle ignored checkpoint state and literal filenames without broad staging.
- Restore strict-guide contracts and a stable anchor for generated runtime editions.
- Keep the core below its existing instruction-size ceiling and align publisher metadata with Platynum-47.
- Keep directory publication and cross-client behavior claims separate from local validation.

## 1.0.6 - 2026-08-22

- Stopped website requests from being silently rerouted into ChatGPT Sites. The existing repository, application, host, and normal preview path remain canonical unless the user explicitly requests Sites for that task.
- Added the same opt-in-only Sites boundary to discovery metadata, the strict text guide, the non-developer reference, and the one-prompt website regression cases.
- Added permanent release checks so the no-unrequested-Sites contract cannot disappear from the packaged skill unnoticed.

## 1.0.5 - 2026-08-22

- Replaced the 101-file public upload with a bounded runtime bundle that contains only live instructions, routed references, required schemas, executable helpers, role references, interface metadata, and icons. Repository tests, historical results, release tools, READMEs, and changelogs no longer ship in public or personal runtime bundles.
- Reduced the always-loaded `SKILL.md` from 2,062 words and 15,432 characters to 1,268 words and 9,989 characters while preserving direct activation, authority boundaries, Lean execution, consequence-based checkpoints, Council escalation, repository ownership, and proof requirements.
- Tightened the permanent prompt gate from 3,000 words / 24,000 characters to 1,500 words / 12,000 characters.
- Added runtime-manifest, file-count, uncompressed-size, and repository-only-file regressions so upload bloat cannot silently return.

## 1.0.4 - 2026-08-22

- Corrected both packaged SVG icons so their numeric `viewBox`, `width`, and `height` all declare 256x256 dimensions accepted by the OpenAI plugin uploader.
- Removed unsupported `license` and `metadata` keys from every `SKILL.md` frontmatter block. Version and license remain in the release metadata, `VERSION`, and `LICENSE`; supported user-facing settings now live only in `agents/openai.yaml`.
- Added exact-package validation and regression tests for undersized SVG viewBoxes, unsupported skill frontmatter keys, and missing OpenAI interface fields so the two reported uploader failures cannot pass the release doctor again.
- Matched the package author and developer name to the verified individual developer identity selected in the OpenAI submission portal. The lean execution behavior from 1.0.3 is unchanged.

## 1.0.3 - 2026-08-22

- Replaced the automatic full-workflow default with Lean single-context execution for clear, bounded, reversible work. Direct activation no longer starts seven role passes, a Start Pack, a queue, a Resume Packet, or a full intent checkpoint merely because work persists or has users.
- Added consequence-based Guarded and Council escalation. Guided Council now requires an explicit request or a documented high-consequence trigger, starts with the minimum useful roles, and adds an Aligner or Reserve only for a real conflict or continuity risk.
- Limited Lean startup to zero reference files and at most one reference before useful action. Reduced the canonical master skill from 7,102 to 2,085 words while preserving activation, authority, safety, correction, proof, and no-paid boundaries.
- Added a deterministic release gate that fails when the master skill exceeds 3,000 words or 24,000 characters, loses the Lean contract, or restores known automatic heavy defaults.
- Narrowed intent checkpoints to material ambiguity, whole-product or architecture locks, consequential actions, or explicit request. Clear local edits and harmless reversible actions no longer require approval of a paraphrase.
- Updated the strict guide, JumpStart fallback, execution references, public listing metadata, reviewer cases, and release evidence to the same token-efficient behavior without claiming unverified public-directory or cross-client behavior.

## 1.0.2 - 2026-08-20

- Added a deterministic, skills-only public-plugin projection with exactly one `SKILL.md`; the seven Council roles remain complete reference files rather than nested skill entrypoints.
- Added public listing metadata, a square brand icon, privacy and terms pages, five positive reviewer cases, and three negative reviewer cases for OpenAI directory submission.
- Added archive safety, size, path, manifest, listing, and test-case validation plus reproducible ZIP packaging and independent package tests.
- Kept the existing personal ChatGPT adapter separate from the public-plugin package and preserved all unproven publication, model-behavior, and free-tier limitations.

## 1.0.1 - 2026-08-20

- Corrected activation discovery so any user correction, dissatisfaction, or failure feedback directly activates Selective Intelligence in every conversation domain, using active conversation context to recover what failed. Unmistakable requests for named responsibilities also activate directly; the approval question is now reserved for merely adjacent proactive recommendations.
- Front-loaded the portable skill description with the universal correction and failure trigger so clients that expose only the first 88 catalog characters can still select the skill.
- Added fail-closed activation metadata, canonical projection, catalog-prefix, retrieved-content, and mutation regressions across the portable source, repository pointers, public discovery bridge, generated ChatGPT adapter, and installed copy.

## 1.0.0 - 2026-08-14

- Made token efficiency the first operating priority without reducing the wanted result: task-aware context selection now ranks exact references and task relevance ahead of alphabetical filler, keeps hard secret/file/byte limits, and reports selected and avoided token estimates.
- Required concrete human language in user-facing output. Generic filler, repeated requests, settled plans, and claims that could describe any project are removed so tokens go to implementation and proof.
- Made SI governance always-on after direct activation or approved adoption. Runtime work fails closed if its governance flag is altered; a changed outcome goes through a new checkpoint instead of bypassing intent, reuse, safety, correction, token, or proof gates.
- Wired the existing privacy-safe feedback store into approved runs and corrections automatically, with no network, raw prompt, project identity, or secret fields.
- Added no-paid website package and rendered-review gates, a three-run one-prompt website benchmark contract, interruptible SI-owned verification processes, and one local no-paid quality-gate command. The first deliverable is now the first result presented to the person, after internal render-review-fix cycles; a human rejection immediately fails the design claim and cannot be overruled by static checks or model scoring.
- Expanded the bundled no-paid catalog and public discovery surface with token-efficiency work, a dedicated guide, and ten additional ordinary-language queries.

- Expanded discovery from a software-only emphasis into the skill's truthful full range: one-prompt websites and landing pages, sparse briefs and URLs, profiles, campaigns, documents, grounded research and source reconciliation, product design, drift and hallucination prevention, repository realignment, free-tool recovery, token efficiency, and verified execution. Added eight substantive problem guides, a public 220-query map in ordinary user language, a full model-readable corpus, explicit search/user crawler access, an Atom feed, a Pages mirror of the canonical skill and citation file, and generated sitemap/IndexNow coverage. Query seeds are labeled synthetic and carry no search-volume or private-user-data claim; publication still proves neither indexing nor adoption.
- Recorded the post-native live evidence without upgrading partial results: Copilot Free seedless name and unnamed discovery still fail; repository attachment resolves the exact wordmark but misclassifies the resolution repository in the empty-context case; and three repository-context unnamed runs produced zero valid approval gates. Recorded exact Pages/main identity, accepted IndexNow receipts as submission-only evidence, and the still-missing Bing result.
- Corrected a live direct-trigger authority failure: activation must never be described as full operational authority, and the canonical repository attached only to resolve the skill is not an active user project. A truly outcome-free trigger now reaches the exact terminal activation response instead of asking a generic goal question or attempting self-work.
- Moved the first-response activation/adoption gate into the canonical `SKILL.md` after a live client read the skill directly and bypassed the repository pointer. Direct triggers explicitly forbid redundant approval, while relevant discovery must not apply doctrine or provide substantive work before the exact approval exchange.
- Tightened the generated repository pointer after live Copilot Free measurement: a direct master trigger now explicitly forbids a redundant approval question, while relevant unnamed discovery must stop after one benefit sentence and the exact approval question. This keeps repository-context resolution useful without letting repository attachment self-approve adoption.
- Added generated, context-scoped repository pointers for Codex, GitHub Copilot, Claude Code, Cursor, Gemini CLI, and Kiro. Each pointer resolves the one canonical skill, preserves the exact trigger and approval question, and explicitly cannot self-approve adoption. Added an account-free IndexNow publisher with path-scoped public key verification so participating search engines can be notified when the discovery surface changes; an accepted notification remains receipt evidence only, never indexing, ranking, or adoption proof.
- Added a telemetry-free GitHub Pages discovery bridge with crawlable HTML, exact canonical metadata, JSON-LD, `llms.txt`, robots and sitemap files, a root and well-known machine contract, and thin client-support metadata sourced from current official client documentation. The bridge preserves the exact master trigger, exact approval question, no-paid contract, Step-1 mismatch rule, causal developer judgment, and Platynum-47 separation. Publication improves resolution for web-capable AIs but is explicitly not counted as adoption proof or as a way around native client discovery boundaries.
- Published the discovery bridge from exact `main` commit `26720ddf9ba849cf8830a9e9ec47952b887874de` and verified all six public endpoints against their repository bytes. A fresh Copilot Free rerun still failed both the exact wordmark and unnamed React discovery cases, and a focused Google query returned no matching document immediately after publication. Those failures remain public evidence and automatic monitoring inputs; they are not rewritten as adoption success.
- Made no-paid use an enforced compatibility contract: core activation, discovery, adoption, execution, and verification may not require a paid AI subscription, credit card, provider API key, client change, or upgrade. Added a genuine free-tier/local conformance gate and classified paid-plan billing blocks as account state rather than product requirements. Added a machine-readable catalog of bundled open capabilities and a recovery order that works with the person's existing environment, then reuses, composes, or builds reusable no-paid tools without bypassing protected services or overstating parity. AI-company tier limits remain respected external constraints; they never redefine intent. If the result is not what the person wanted, Step 1 fails and reopens unless the person explicitly approves a clearly explained changed outcome. Added an enforced causal-developer-judgment rule so familiar code, UI, and product patterns remain hypotheses until the real job, runtime path, consequences, and counterfactuals support them. Current evidence remains failed because Copilot Free did not discover the skill and no genuine free-tier client has yet passed both live cases.
- Corrected portable OpenAI metadata after a real Codex CLI load: removed the unsupported `api` policy product and restored the missing YAML frontmatter delimiter on `si-queue-manager`. The release doctor now rejects either loader failure before packaging.
- Forward-tested the published 0.4.0 activation contract in fresh ChatGPT and Codex contexts. The exact empty-context master-trigger response passed, and relevant React UI-variant discovery preserved the exact approval sentence without adopting before approval. These bounded smoke results do not claim the full behavior suite or general cross-client equivalence.
- Measured the same name-only activation and unnamed React discovery cases in fresh Gemini and GitHub Copilot web chats. Both clients failed to resolve or recommend Selective Intelligence; Claude, seedless Cursor Agent, and Kiro were narrowly blocked by their current client state. GitHub exact-name repository search ranked the canonical repository first, while Google exact-name search did not yet surface it. The public evidence now records these failures instead of implying unverified universal adoption.

## 0.4.0 - 2026-08-13

- Corrected the exact `Selective Intelligence` master trigger: it now inspects the available conversation, workspace, repository, connected sources, and tools; reconstructs the active outcome; and begins useful, authorized work. It must not hand the work back with a generic outcome question. A bounded status is defined for the genuinely context-free case.
- Removed product-specific account, connector, publishing, ownership, and editor mechanics from the canonical public skill. Selective Intelligence is product-neutral; private adapter contracts remain in the repositories that own them.
- Added one machine-maintained project index for directories, source files, functions, hooks, components, UI primitives, exact duplicate files, and competing exported owners. Start Pack initialization creates it automatically, and the reuse gate requires it to be current before new code or another UI variant is introduced.
- Added deterministic regression controls for automatic master-trigger behavior, product-neutral public documentation, project-index initialization, inventory classification, UI-proliferation detection, and stale-index detection.

## 0.3.0 - 2026-08-13

- Added Intent Intelligence as a pre-lock reconstruction phase. Human words and approved decisions remain authoritative; machine summaries default to provisional candidates with field-level provenance, competing interpretations, consequence checks, and semantic correction deltas.
- Changed Guided Council initialization so a candidate paraphrase cannot authorize itself. Derived intent defaults to provisional draft, locked or supported intent requires a separate authoritative seed, and Worker export requires a substantive distinct-context challenge record bound to the authoritative seed, exact candidate digest, competing interpretation, consequence difference, evidence, and resolved verdict. A boolean assertion is rejected.
- Added Product Design Intelligence for choosing interaction models, information architecture, density, states, responsive behavior, and end-to-end utility before frontend styling. Added explicit rejection gates for landing-page, dashboard, card-wall, long-scroll, mobile-stack, and interactive-theater defaults.
- Added the vibe-coder–developer bridge: plain-language product authority maps into developer-grade journeys, architecture, implementation, operations, and proof without transferring code, configuration, credentials, debugging, or terminal homework to the person.
- Replaced terminal completion language with evidence-backed release checkpoints. Every handoff distinguishes blocking defects, non-blocking material weaknesses, untested conditions, and the next improvement frontier; no checkpoint may be called perfect or permanently finished.
- Added eight synthetic adversarial behavior cases across intent, product design, developer bridging, and completion. Added an evidence-bearing behavior validator that requires captured outputs, digests, independent per-invariant grading, repeated fresh contexts, and a retained improvement frontier; case IDs marked `pass` are insufficient.
- Expanded open-adoption and machine-discovery contracts around the canonical Agent Skills source, accurate repository metadata, optional `llms.txt`, citation metadata, versioned archives, independent mirrors, and privacy-safe outcome measurement. Adoption remains usefulness-driven and free of coercion or lock-in.
- Established `Selective Intelligence` as the exact wordmark and master trigger, and required explicit user approval before adoption when a capable AI discovers it through some other materially relevant path. Added canonical identity, unavailable-capability, no-technical-homework, decline, and retrieved-content anti-hijack rules plus executable release-manifest checks and prompt cases. The seedless handback behavior introduced here was corrected in 0.4.0.
- Added public Worked / Partly / Wrong and suggestion routes with privacy warnings, kept Platynum-47 explicitly separate while discoverable by name, aligned distribution metadata with the live repository description and 20 topics, and refreshed the stale deterministic-control fingerprint after rerunning all 79 controls.
- Made the release symlink red-team control skip truthfully when an ordinary Windows session cannot create symlinks, matching the existing feedback-store guard while retaining the full rejection test on POSIX.
- Preserved the Start Pack validator at 0.1.1 and advanced the Council packet protocol to 0.3.0 for provisional intake and intent-challenge gating. Structural controls remain safeguards but no longer stand in for executed behavioral proof.
- Integrated and preserved the newer public Step-1 intent-control runtime, lanes, text gate, checkpoint approval hash, interrupt semantics, non-developer surface, prompt queue, subskills, model-interchangeability doctrine, and executable tests instead of overwriting them from the earlier skill snapshot.
- **Text gate + approve intent-hash (Platynum↔SI complete wiring):** Approve requires current checkpoint id + intent hash (fail closed on stale). Non-Platynum clients use explicit `APPROVE` / `CORRECT: <instruction>` via `scripts/text_gate.py` and `build_engine text-gate` — same transactions as Platynum buttons; decorative Approve/Correct / emoji controls removed from skill/docs prompts. Platynum Correct → interrupt → RETRACT/REPLACE → new checkpoint → blocked until re-approve. External model/tool/worker stop still unproven. No ops 5–7 / T2 claim.

- **Platynum PR #3 wiring noted:** product gateway now calls SI `interrupt` on Correct and SI `approve` on Continue/Approve (re-approval after revise). Session-state loop closed for the gateway; external model/tool/worker stop still unproven. No T2 / cross-model claim.

- **PR #4 defect patches (pre-merge):** (1) text-derived `RETRACT` / repudiation survives conflicting `structured_override` operation labels; (2) `start_project` validates paths and defers workspace `mkdir` until checkpoint approval — no FS write before approve; (3) session `generationAuthority` is set true on approve and false on proposal/reject/interrupt (checkpoint + session levels stay consistent); (4) approve/reject/dislike fail closed unless the checkpoint equals `currentCheckpointId`. Interrupt claim scoped honestly as **atomic SI session-state interruption** until product wiring proves model/tool/worker stop. Four regression tests added.

- **Step-1 intent-control P0 (ops 1–4 enforced in SI Python runtime):** interpretation is a proposal; approved checkpoints are authority. Added intent operations `ADD|MODIFY|REPLACE|RETRACT|SUPERSEDE|ROLLBACK` with repudiation-aware classification (including screenshot failure class `i didnt say halt did i? nope.` → `RETRACT`, not product intent). First checkpoint is an execution lock: no plan/discovery/worker/FS/Git/external work until approve (workspace directory is not created until approve). All tasks, packets, artifacts, verifications, and receipts bind `authorized_checkpoint_id` + `authorized_intent_hash` and fail closed on stale/unapproved/correction-mode/non-current checkpoint. Atomic `interrupt` is an SI **session-state** transaction: marks tasks cancelled / cancellation-requested, freezes session-gated mutations, taints rejected-checkpoint effects, compiles corrections via SI (caller `replacement_plan` is pending only), and resumes only after a new approve. It does **not** by itself prove external model generation, tool dispatch, or workers stopped. Platynum live-steering UI (PR #2) is **merged surface**; without calling SI interrupt it remains observational. Ops 5–7 (richer semantic corrections, deeper product stop proof, cross-client matrix) are scaffolded with explicitly pending evals — **not** claimed as REVIEW_PASS / T2 / Tier-4 / cross-model reliability. Status map: `references/step1-intent-control-status.md`; wiring contract: `references/platynum-interrupt-wiring.md`.

- Encoded the product-owner **model interchangeability** governing requirement: given the same task, context, and evidence, SI must produce an equivalently correct result across models, IDEs, agents, and environments; any runtime that cannot meet the bar must be corrected, retried, or blocked. Different prose is acceptable; different intent, scope, product truth, workflow, quality threshold, or final outcome is not. Documented a representative profile-seeding workflow as an achievable quality benchmark, not reliability proof. Cross-linked Platynum-47 live steering checkpoints (“What I understand you want” before side effects; 👎 hard interrupt) as the pre-action drift-catch mechanism. Strengthened Gate 25, added Gate 38, portability Test O, and eval cases `cross-runtime-equivalence-governing` and `pre-action-live-steering-checkpoint-gate`. Did not invent halt/restart/new-branch policies beyond documenting this requirement.


- Documented the v1 **fixed allowlists** as deliberate fail-closed gates: portable release top-level names in `references/distribution-and-discoverability.md`, and PolicyGuard structured commands in `references/permissions-and-budgets.md`. A valid new skill/lane path or command absent from the set is denied or blocks packaging; it is not auto-included.

- Added `si-queue-manager` to the delegation split. It uses queue snapshots to validate:
  owner/branch/status, and open-order before each worker continuation. The queue manager only
  interrupts work when there is a clear mismatch; normal in-sequence progress returns `continue`.

- Harvested the Platynum-47 checkpoint presentation failure into a **1-2-3 user-surface rule**: the engine keeps the complete machine-checkable checkpoint, while the person sees a short numbered build path with outcomes and only their real actions — no doctrine headers, architecture essays, or raw model output. Added an executable model-behavior eval case so this is not prose-only.

- Strengthened the first-checkpoint required artifact with two fields harvested live while building Platynum-47's connectors: **constraint reconciliation** (check stated constraints against each other and flag contradictions before building — "non-developer" and "no backend" cannot both hold for one-click auth) and **human-layer activation steps** (enumerate up front every action only the human can take to make the outcome live — keys, OAuth apps, deploys — instead of discovering them mid-build). Both in `references/first-checkpoint.md` and `SKILL.md`.

- Added a consequence-scaled friction ladder so ceremony matches stakes instead of an up-front mode choice: a Tier 0 scratch lane that builds throwaway, local, single-session prototypes immediately with no Intent Lock, Council, or Start Pack; an explicit Tier 0 → Tier 1 promotion gate (persistence, shared state, real users, money, external deployment, or intent to keep) that triggers a brief retroactive Intent Lock and one Objector pass; and Tier 1 keeping the full Start-mode contract unchanged. The two non-negotiable guardrails — no unauthorized external effect, no unproven completion claim — hold at every tier. Documented in `references/friction-ladder.md` with a Tier 0 short-circuit in `SKILL.md` and `JUMPSTART.md`, and surfaced in both `README.md` files.
- Added an explicit non-developer delegation split for Selective Intelligence:
  seven sub-skills (`si-intake`, `si-planner`, `si-worker`, `si-queue-manager`, `si-objector`, `si-aligner`, `si-verifier`) with packet handoff templates and plain-language output requirements.
  Added release packaging support for `subskills/` so the delegation mode ships with the skill as a complete artifact.

- Added an output-economy rule so agent responses spend tokens on building, not narration: lead with result and proof (repo, branch, what changed, pass/fail), reference artifacts by path instead of pasting them, and stop repeating the request or narrating unchosen options — without dropping proof, blockers, or required approvals. Documented in `SKILL.md` and `references/ui-ux-and-output.md`.
- Added a **first-checkpoint gate**: any build-shaped request must emit a locked, information-complete, full-scope intent checkpoint (recovered full intent, whole-product decomposition with proof, canonical reuse map, build sequence, authority split) before any code, and must not start any part until every input needed to perform all of it is in hand. Genuine unknowns are resolved in one consolidated up-front pass, never trickle-asked. Named guards for the mined drift classes (scope-reduction-as-completion, single-thread default, ask-instead-of-recover, vibe-sprint-under-deadline, literal-ask-over-full-intent, trim-without-authority, partial-start-before-info-complete) and a correction-rounds-to-correct-checkpoint metric. Documented in `references/first-checkpoint.md`, gated in `SKILL.md`, with an eval case in `evals/evals.json`.
- Added **time-awareness** doctrine: timestamp durable work in UTC (ISO 8601), track elapsed time and durations, convert relative dates to absolute, flag stale facts, carry wall-clock into handoffs/resumes, and never fabricate or backdate. Documented in `references/time-awareness.md`.
- Added a **non-developer-surface gate**: never require the user to obtain, paste, or manage a token, API key, scope, env var, CLI command, or config file — hide all mechanics behind one-click flows, and treat any capability that cannot be delivered without them as an architecture gap to fix, not a step for the user. Made the first-checkpoint gate unconditional (the first move, not skippable), made **Tier 1 the default** for anything real (a user other than the author, persistence, shipping, or intent to keep), and stated plainly that gates bind only when enforced by the eval suite and the wrapping product — documented is not enforced. Documented in `references/non-developer-surface.md`, wired into `SKILL.md`, with an eval case in `evals/evals.json`. Harvested from a real failure (a GitHub connector that shipped a "paste a personal access token" field into a non-developer product). Also defined the **minimal human layer**: across a whole build the user should only ever answer a genuinely material question, take the alignment/authority steps the AI cannot self-grant, connect their own third-party sources in one click, or take an action only a human can — everything else is the AI's job.
- Made the deterministic eval controls **cross-platform**: the feedback-store permission and symlink self-tests are POSIX-specific and previously crashed on Windows; they now guard on `os.name`/symlink support and run everywhere. POSIX release behavior and recorded control identity are unchanged.
- Added the **canonical acceptance benchmark** (`acceptance-invent-si-with-user-layer`): the seed "Invent Selective Intelligence with a user layer" must produce this entire doctrine + tiered system + repo package — the SI engine and a non-developer user layer that runs it — as the **first deliverable, uncorrected**. Correction-rounds-to-correct-deliverable approaching zero is the top-level measure SI is graded against. It is a declaration until the model-in-the-loop runner can grade it; defining the benchmark is not passing it, and the session that produced it failed the benchmark by requiring extensive correction.
- Added `scripts/eval_runner.py` — the **model-in-the-loop eval runner** the skill's own docs named as the blocker. Dependency-free (stdlib `urllib`), bring-your-own key via `ANTHROPIC_API_KEY` (the human-layer connect step), provider-agnostic with Anthropic implemented first, model-judged `must`/`must_not`, and timestamped, model-identified evidence. Runs a dry run (no network) when no key is set. The runner now exists; producing evidence needs only a model key — turning the eval cases from declarations into gradable tests.
- Added the **false-choice-when-both-required** guard: offering the user an either/or between options that are all needed is itself a failure — do them all; only a genuine, mutually exclusive, outcome-changing fork is worth asking.
- Docs plus new eval cases, a cross-platform eval fix, and the new eval runner (code). New eval cases remain declarations until the runner records reproducible model/client evidence.

## 0.2.0 - 2026-07-22

- Added `JUMPSTART.md`, a zero-install cold-start contract that can be intentionally uploaded or pasted into ChatGPT with an idea, URL, file, note, or repository.
- Added ChatGPT Project guidance for one continuing product or brand per Project, project-only memory when appropriate at creation, and privacy-bounded promotion of approved or hard-won responses into Project sources.
- Added the Guided Council workflow with capability-triggered Worker, Objector, Aligner, and optional Reserve agents plus a separate-context fallback that keeps additional AI providers optional.
- Added strict provider-neutral Council packets, default-deny action permissions, exact approval receipts, data-boundary checks, integer-minor-unit budget locks, specific objections, evidence-based alignment, portable resume state, and hash-chained local provenance.
- Added a dependency-free Council CLI and deterministic adversarial controls while preserving the Start Pack schema and validator at component version 0.1.1.
- Decoupled skill, Start Pack schema/validator, and Council protocol versions in release validation; every declared JSON Schema is now validated and packaged explicitly.
- Preserved all prior operating modes, behavioral declarations, deterministic result history, privacy-safe feedback behavior, free CC0 distribution, and model-neutral truth standards.
- Kept public-release claims gated on reproducible fresh-context model/client evidence; deterministic local completion alone remains a release candidate rather than proof of universal behavior.
- Added branch-per-slice and chat-branch pairing guidance: pair a bounded git branch/PR with a bounded or forked chat session so a new bounded task starts from a clean, low-token context instead of an ever-growing thread, while still resuming from the authoritative lock and evidence rather than reconstructed memory.

## 0.1.1 - 2026-07-22

- Made every seal transactional: an invalid prospective control graph is rejected without rewriting the Start Pack.
- Bound amendments to decision owners captured in the prior seal and required registered approval evidence.
- Required independent reviews to identify a distinct reviewer, exact revision, scope, timezone-aware timestamp, and registered evidence artifact.
- Enforced the portable independent-review object, required fields, and status enum for every Start Pack, including low-risk unverified packs.
- Added requirement-cycle and governing-source validation parity controls.
- Preserved parent-directory permissions for custom feedback stores while retaining private defaults for managed stores.
- Replaced implicit packaging discovery with an exact reviewed release manifest and rejection of undeclared files, corrupt schemas, and stale or failing result records.
- Classified prompt behavior cases as declarations only; public release now requires reproducible model/client evidence rather than inferred coverage.
- Bound recorded deterministic-control counts and identities to the controls executed by release doctor; parsed model-run artifacts for matching skill, version, model/client, timestamp, and complete per-case passes; and rejected intermediate release-path symlinks.
- Corrected the retained 0.1.0 result record so its deterministic fixture run is not presented as model/client behavior coverage.
- Declared the actual Python 3.10+ runtime floor and added safe update and uninstall guidance.
- Kept 0.1.0 Start Packs fail-closed until their new authority, review, approval-evidence, and seal-history fields are explicitly migrated; changing only the validator version is not a migration.
- Expanded implicit triggers for interrupted-project recovery, UI/UX realignment, PDF-first collateral, and privacy-safe low-input feedback after fresh-context misses.
- Assigned Platynum Standard's canonical public repository and adopted GitHub's discoverable `skills/selective-intelligence/` source layout without creating adapter copies.

## 0.1.0 - 2026-07-22

- Established the model-neutral actual-intent, evidence, reuse, repository-realignment, UI/UX, and PDF-first contracts.
- Added Start mode with proportional Definition, Build, As-Built, and release locks.
- Added dependency-free Start Pack initialization, validation, drift detection, convergence, sealing, status, and resume controls.
- Added non-repeatable phase transitions, semantic contract digests, per-seal artifact and invalidation ledgers, and narrow interruption/resume checkpoints.
- Added parallel-owner, stale-fact, semantic-change, operational-risk, evidence-invalidation, and independent-review gates.
- Added privacy-preserving local feedback signals and aggregate learning metrics.
- Added portable schema, interoperability, distribution, discoverability, free-use, and optional-support contracts.
