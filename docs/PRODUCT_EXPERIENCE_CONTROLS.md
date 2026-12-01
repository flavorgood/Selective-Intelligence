# Product experience controls

These are ecosystem-wide controls enforced through the four overarching systems. They do not replace the four systems or change product eligibility, verification, payment, privacy, or consent requirements.

## Non-scroll expandable

Every default view starts inside the full usable viewport. Primary content and the first meaningful action are visible without scrolling or clipping. Additional content expands or opens on explicit intent; it is not removed. Verify the actual host, including embedded frames, not merely the inner page. Test narrow portrait and desktop for fresh, returning, loading, error, and verification states; keep accessibility and keyboard access intact. Do not use overflow suppression to hide required content. Document and review accessible reflow exceptions rather than forcing tiny text.

## Value first and timely onboarding

Deliver a meaningful, truthful product outcome or useful preview before requesting account creation whenever the product can safely do so. Time from cold navigation, not from after initialization. Pick product-specific value, signup, and ready milestones. Distinguish when an action is available, when the user completes it, and when an outside provider confirms it. Measure the happy path plus recovery on the actual host and mobile viewport. Product-specific rewards, actions, and timings are not transferred to unrelated products.

Pull Party first-run acceptance: the eligible guest sees the actual free card reveal with no interaction; Claim Free Card is the first required tap, and it leads straight to signup. Signup visible before 30 seconds. Before 60 seconds on the fast path: signup completed, Facebook code visible with its claim action available, and deposit entry available to eligible users. Facebook credit settlement and any required verification are separate outcomes. Do not silently spend, grant duplicate prizes, fabricate eligibility, or gate deposit on Facebook. All timings remain unproved until the existing flow or a candidate passes them.

## Roles and backfixing

- Selective Intelligence chooses the owning surface and refuses completion when required evidence is absent or fails.
- Infinity indexes the shared contract, surfaces and accountable owners, so every product reuses the same rule rather than cloning it.
- LISA records observed viewport, navigation, timestamp, user actions, and milestone evidence, identifying untested states instead of inferring a pass.
- Reverse Osmosis sends failures back to the owning lane and accepts fresh proof after fixes; it does not use receipt movement as release authority.
- Start with the existing surfaces and backfix their owning routes; do not add parallel shells. Known starting queue: Pull Party guest first-run (read-only inspection until directed); BLU U private preview (recheck actual host separately); TradeScout public entry and hosted profiles; MealScout; Sway; and FlavorGood Models. No unmeasured surface is compliant by default.

The portable evaluator in `skills/selective-intelligence/scripts/product_experience_gate.py` consumes measured evidence. This repository gate does not, by itself, wire browser probes or release enforcement in the four systems or in product repos.
