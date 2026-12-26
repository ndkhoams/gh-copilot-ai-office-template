# Project-root `_ai/` starter

`project-root.example/_ai/` is a reusable governance starter, not a copy of
any live office or project data. Copy it once into a project's root as `_ai/`,
then customize the copied files. Keep work products outside this starter.

## Adoption stages

0. Confirm the repository/project root and the files the task is allowed to
   change. Do not treat a sample folder as authority to modify unrelated paths.
1. Copy the starter and establish `RULES/`, `DECISIONS/`, `ARCHITECTURE/`,
   `AGENT-BOOT/`, `checkpoints/`, `sandbox/`, `references/`, `releases/` and
   `skills/`.
2. Record binding rules, decisions with rationale/status, and architecture
   boundaries in their respective folders.
3. Use a separate bootstrap prompt per role. Each prompt states its role,
   allowed scope, required inputs, output/report path and escalation rules.
4. Maintain `MANIFEST.json` for the pilot's authoritative inputs and
   deliverables. Record path, version or source revision, SHA-256, owner and
   status; never place credentials or personal data in it.
5. Start with a checkpointed pilot. Capture the starting state, evidence,
   next checkpoint, blockers and responsible role. Do not claim completion
   based only on chat.
6. Put temporary outputs only in `sandbox/`. Configure maximum age and item
   count in `sandbox/retention.json` before enabling cleanup. Cleanup is
   limited to that sandbox; preserve anything referenced by the manifest,
   an active task or a release. Never run broad/root deletion commands.
7. Keep `skills/INDEX.md` generated from local Markdown skill files with
   `python3 scripts/update-skills-index.py --skills-dir _ai/skills`.
   Store external references with source and revision/date; publish release
   notes under `releases/`.

## Updating older installations

The normal template updater preserves `local/`, `.env`, `data/`, `work/` and
`_ai/`.
It updates `project-root.example/`, not an already copied `_ai/`. Read the
release notes, compare the new starter with your `_ai/`, and merge desired
changes manually. Do not copy the starter over a customized `_ai/` wholesale.
