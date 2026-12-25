---
name: lean-hoare-code-proof
description: >-
  Use to prove or bug-hunt a repo's critical functions in Lean 4 via Leanified
  Hoare Logic (Cert/Flight/Breeze lanes) and keep a scoped, CI-checked proof
  base.
---
# Lean Hoare code proof

Build a small, honest, machine-checked **proof base** for a repository using Meta's Leanified Hoare Logic (LHL) method from "Code Proof For Everybody" (Dec 2026). LHL embeds Hoare triples `{Pre} code {Post}` in Lean 4: for all terminating runs from a Pre state, Post holds and no runtime error occurs. The Lean kernel checks every proof; the agent is an untrusted helper. This is **not** "port the repo to Lean": prove one precise property of a few high-value functions, and say exactly what was and was not shown.

## When to use
- "Prove this function/parser/module is safe", "find bugs with Lean", "formally verify", "does this CVE patch really fix every input?".
- Not for: whole-repo rewrites, performance tuning, or claims about termination/concurrency/hardware that the lanes cannot support.

## Inputs
- Repo path (+ commit). Target functions or a request to choose them. Property in words (optional; derive and confirm if absent).
- Autonomy: interactive (default) or autonomous. If autonomous, log every decision in `DECISIONS.md`.
- Where to run: the box shell (needs `git`, `python3 >= 3.11`, network for first build) or delegate repo work to a cloud coding agent with these same instructions.

## Method in one paragraph
Pick a lane by where the program's semantics comes from: **Cert** (C only; certified CompCert `Csem` via ProofCert; strongest, days–weeks), **Flight** (any language; LLM-generated per-program semantics validated against the real compiler by conformance tests; mechanical translation; days–weeks), **Breeze** (any language; agent encodes code directly into the LHL language and vibes a spec; minutes; bug-finding). Details, definitions and invariants: `reference/method.md`. Ordered checklist: `reference/checklist.md`. Report format: `reference/report-template.md`.

## Workflow
1. **Survey.** Run read-only: languages, build, tests, trust boundaries (untrusted-input parsers, auth, memory, money, persistence, concurrency). Note the commit SHA. Work in a disposable worktree/container; Lean `#eval`, macros and replay harnesses execute code.
2. **Pick high-value logic.** Rank functions by impact × provability (small, sequential, few callees). Take 1–3. State each claim in one sentence: "For all inputs with <Pre>, <f> never faults and <Post>." Write `INPUT.md` (source path+sha, informal spec verbatim, lawful input domain, unspecified choices, tests). Prefer one security property over full functional correctness.
3. **Choose the lane** (table in `reference/method.md` §4); propose it and the reason; get the human's choice when interactive. Escalate Breeze → Flight → Cert only by re-approving statements; no theorem transfers between lanes.
4. **Set up Lean.**
   - If upstream tooling is available, prefer it: `npx skills add facebookresearch/code-proof` (or clone `github.com/facebookresearch/code-proof` and `bash install.sh`), then `bash scripts/preflight.sh --lane <lane> <paths>` from the installed skill folder, and follow its `breeze/BREEZE.md`, `flight/FLIGHT.md` or `cert/CERT.md` for lane mechanics. Mention to the user that it is third-party code.
   - Otherwise install elan if missing: `curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none`, `export PATH=$HOME/.elan/bin:$PATH`. Read the toolchain from the LHL repo's `lean-toolchain` (v4.35.0 at release) and `elan default <toolchain>` (`lake new` fails with no default toolchain).
   - Create the package: `lake new <name> lib` (`math`/`math-lax` templates only if you need Mathlib). Set `lean-toolchain` to LHL's, append to `lakefile.toml`:
     ```toml
     [[require]]
     name = "LHL"
     git = "https://github.com/facebookresearch/leanified-hoare-logic"
     rev = "<exact commit sha>"
     ```
     `lake build` must pass, and a file with `import LHL.Core` + `#check @LHL.Holds` must elaborate. Concurrency library (builds fine as a dependency): `lake build LHLConc`, then `import LHLConc`.
   - Put run artifacts in `.code-proof/<lane>/<name>/` inside the repo; add it to `.git/info/exclude` until the owner asks to commit. Never edit the code under check (Cert rewrites go to a `safec/` copy with `C_MODIFICATIONS.md`).
5. **Encode → spec.** Breeze: translate to an LHL `Program`, ledger every approximation (exact/over/under/divergent), `checkProgram prog = true := by decide`, run the interpreter on tests, differential-test natively in isolation. Flight: mechanical frontend → `Translated/`, validate semantics against the pinned compiler, write per-function models. Cert: extract C to Lean. Write the spec (`Spec`, `LHL.Holds spec prog`), check it accepts right outputs and rejects a wrong one, get approval, then **freeze** (hash) before proving.
6. **Refute first, then prove.** Try a concrete counterexample via the interpreter; else prove with semantic reasoning, Hoare rules with explicit loop invariants, WP, or VCGen. Modularize per function with contracts; clients use contract theorems. Budget ~25 compiles per target; if unresolved report **inconclusive**, never weaken the claim.
7. **Track gaps.** `sorry` is allowed only in draft files and must be listed in `obligations.toml` (lemma, file, blocker). Accepted files: no `sorry`, `native_decide`, new `axiom`, `#eval`, `macro`/`elab`, `unsafe`, `IO`; `#print axioms` ⊆ {propext, Classical.choice, Quot.sound}.
8. **Replay.** Confirm every counterexample on the unmodified source with a legal input in an isolated harness (no network/prod data). Unconfirmed = "bug suspected". For vibed semantics add differential and mutation testing.
9. **Link to code.** Maintain `.code-proof/INDEX.md`: function → path → commit/sha256 → lane → theorem → status → assumptions. Hash covered files so drift is detected.
10. **CI.** One `check.sh`: `lake build`; no `sorry`/new axioms outside drafts; axiom audit; frozen-statement and source-hash checks; re-extraction/re-translation diff; known counterexamples still reproduce. Exit code distinguishes pending obligations from failure. Wire it to run when covered files change.
11. **Report** with `reference/report-template.md`: lane, claim, theorem, evidence, assumptions/trusted base, not-covered list, proposed fixes (not applied), next step.

## Outputs
`.code-proof/<lane>/<name>/{INPUT.md,LEDGER.md,Verify*.lean,REPORT.md,...}`, `.code-proof/INDEX.md`, `check.sh`, and a final report in chat. Keep proof effort proportional: a first pass is 1–3 functions.

## Guardrails
- Never say "verified", "guaranteed" or "bug-free" without lane + scope + limits. A proof covers the encoding/semantics plus the spec, not the physical system or full intent. Cert excludes termination, concurrency, compiler binaries and ISO-C differences such as signed overflow wrapping.
- Do not change the claim to make a proof pass. Statements are owned by the human; get approval before freezing.
- Verification does not authorize fixing source, opening issues/PRs, or contacting maintainers. Proposed fixes are tested on a scratch copy only and labelled outside proof coverage.
- A missing proof never confirms a bug; only native replay of a legal input does.
- Run untrusted code only in an isolated boundary. Heavy Lean builds: serialize jobs, watch memory; a timeout is "unfinished", not evidence.
- If a tool or toolchain is missing, STOP and report the exact prerequisite; reasoning never substitutes for a Lean check.
- Pin everything (Lean toolchain, LHL commit, upstream skill commit); the upstream repos are early research releases and may change.
