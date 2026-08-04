# Note to the spec owners — two count/attribution slips outside the errata register

Non-functional working note, written by Task 7 while authoring `map-08-evidence-registers.md`.

`map-08 §2`'s `Report` column vocabulary covers **only** the three reconnaissance reports
(`design.md` §4.3). A slip in `scope.md` or in `design.md` is therefore not an `FLA-E-###`; it is
reported to that document's owner. Two such slips are recorded here so the errata trail shows where
they went instead of vanishing.

---

## S-1 — `scope.md` O8 branch count (owner: the scope owner). **Already corrected.**

O8 said `Cephla-Lab` carries "four additional branches" and then named three. The authorised remote
query supports **three** (`flow-cell-temperature-controller`, `tec-output-enable`,
`tec-output-use-tcsw`); the five shared heads include `main`.

Corrected in `scope.md` O8 before this pass ran. Recorded here because the slip was in `scope.md`,
not in a recon report, and so is deliberately absent from `map-08 §2`.

**Status: closed.** No action.

---

## S-2 — `design.md` R1 attributes the opcode claim to two sections; it occurs in one

`design.md` R1 (~line 1298) reads: "§2 and §11 both say 'exactly 4 opcodes' and then list five".

In `recon-fluidics-v2.md` the phrase occurs **once**, in §11:

```
rg -c 'exactly 4 opcodes' .specs/features/fluidics-logging-architecture/spec-memory/recon-fluidics-v2.md
→ 1
```

`recon-fluidics-v2.md` §2 (valve switching, end to end) states no opcode total at all — it names
`INITIALIZE_ROTARY = 6` and `SET_ROTARY_VALVE = 11` as `_def.py` constants and describes the wire
protocol. So the erratum `map-08 §2` opens for this instance (`FLA-E-006`) cites `§11` alone, and the
register is one row rather than two.

This does not change R1's substance: the claim is still wrong, and R1's own text already declares its
enumeration a floor rather than an exhaustive set, so a per-instance section attribution being off is
not a gate failure. It is recorded so a later reader does not go looking in §2 for a second
occurrence and conclude the register missed a row.

**Also relevant to the same R1 paragraph.** Three of the six instances R1 leaves for first-hand
adjudication dissolve rather than becoming errata — the commented-out mismatch check (two trees, not
two claims), `wait_for_completion`'s anchor granularity, and the `SF@HEAD` `print()` totals (two
scopes, not two claims). Each dissolution is recorded with its evidence in `map-08 §2`, which is what
R1 asks for in place of a fabricated row. R1's arithmetic of "six remaining instances → six errata"
was never a gate, and the pass came out at three errata plus three dissolutions.

**Status: open, informational.** No change to `design.md` is required for this feature to proceed;
`map-08` records the adjudication either way.

---

## What is *not* here

The opcode figure itself needed no correction on `scope.md`'s side. `scope.md`'s "only 5 of 24" is the
figure the re-derivation produced (`map-08 §2`, the `FLA-E-006` derivation), so no scope-owner note is
warranted for the count — only for the R1 attribution above. `tasks.md` sub-task 7.6 anticipated a
possible `spec-memory/note-to-scope-owner-opcode-count.md`; it is deliberately not written, because
the figure the scope owner recorded turned out to be the correct one.
