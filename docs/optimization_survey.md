# Which compiler optimizations would help uc80?

16 December 2026 · [Compiler reviewed at 3e5ff47](https://github.com/avwohl/uc80/tree/3e5ff47) · [Measurements and examples](early_unix/optimization_survey.md) · [Retention rules](optimization_policy.md)

**Follow-up.** The [five trials](corpus_trials.md) test these priorities
on [500 measured CP/M programs](corpus.md). Only the specialized
byte-search optimization met the retention criteria in that set.
Subsequent trials retained bounded direct-call evaluation for
[speed](optimization_followup.md) and [size](optimization_next.md),
then [short literal output](address_optimization.md) in both presets.
The inventory and priorities below describe 3e5ff47.

**Start with register allocation inside loops, then generalize strength
reduction for array indexes.** Both need the same information about
which values change on each iteration and which survive each exit.
For size, prioritize finding branches that can never run before choosing
which library modules to link.

uc80 already finds loop invariants and moves some of them. It also
reduces constant multiplies to additions and shifts. The main gaps are
following a calculation through temporary variables, recognizing an
address that advances by a fixed amount, and deciding whether keeping
the result in a register saves work after accounting for spills.

The [inventory](#inventory) covers 45 techniques and related groups.
I found 12 present, 20 partially implemented and 13 missing. Disabling
loop-invariant code motion left all 138 correct Unix binaries unchanged
in both presets. In a separate test, enabling that pass reduced cycles
by 28.47% in `worm` by moving a row calculation out of the inner loop.

**Update.** The speed preset now uses [strength reduction](strength_reduction.md)
for integer array sums and adjacent matrix rows. It also uses
[known arguments, string lengths and consecutive squares](speed_review.md).
The survey below describes the earlier compiler.

## What to try first

| Order | Experiment | Evidence and reason to try it | What could erase the gain |
|---|---|---|---|
| 1 | Keep selected values in registers for the hot part of a loop | Register locals save 8.031% overall but slow `cat` by 15.19%. [Moving its saves outside the loop](early_unix/optimization_survey.md#three-assembly-experiments) cut cycles by 15.64% in a test copy. | Some reads fetch real data. Moving one value into BC may force another onto the stack. |
| 2 | Turn repeated index arithmetic into an initial address and a per-iteration step | In [two controlled examples](early_unix/optimization_survey.md#equivalent-c-loops), advancing a pointer saved 24% with a constant stride and 51% with a runtime stride. This can also eliminate an index or repeated field offset. | The pointer uses a register pair. Small constant steps can already be cheap. Check actual loop frequency before enabling anything. |
| 3 | Follow constants and ranges along feasible control-flow paths | For size, cut unreachable calls and dead stores before linking. A [narrower experiment](peer_passes.md#experiments-left-out) saved 318 bytes on `cat` but only 0.823% overall. Broader coverage is essential. | A missed alias, callback or independently reachable entry makes a fact unsound. |
| 4 | Extend invariant detection through chains of definitions and guard potentially unsafe operations | A temporary hid a multiplication from the current pass. A division could move out of a nonempty loop. Both examples improved substantially, but the Unix suite offers little evidence for broad gains from hoisting alone. | A loop may run zero times. Extending a temporary's lifetime may cost more than recomputing it. |
| 5 | Reuse results and loads across branches when the inputs are unchanged | Saving the remainder of a division in `od` cut cycles by 32.17% in a test copy. `memccpy` reloads a comparison argument on each iteration. | Across a recursive call the saved value needs storage private to that invocation. A memory write can invalidate a load. |

These are experiment priorities. The profile percentages are shares of
execution time, and the C examples compare two source forms. Neither is
a prediction of the full-suite gain. The [paired study](early_unix/optimization_survey.md)
measures six existing compiler controls separately.

Of those six, **only register locals cleared 1%**. Loop rotation improved
53 programs and slowed none, but saved 0.848% overall and increased speed
image bytes by 0.901%. Address reuse saved 0.060% in speed mode. Index
narrowing and both hoisting controls left the correct Unix binaries
unchanged. These gaps warrant review under the retention rules. No
compiler settings changed as part of this survey.

## What hoisting and strength reduction mean here

Consider this loop, assuming unsigned 16-bit operands and valid accesses.

```c
for (i = 0; i < n; ++i) {
    t = k + 3;
    sum += a[i * stride] ^ (t * d);
}
```

* **Invariant detection** proves that `k` and `d` cannot change. If the
  assignment to `t` reaches every use and there is no other writer, the
  value of `t` is also invariant. Repeat the proof for `t * d`. The
  current scan treats assignment inside the loop as a reason to stop.
* **Loop-invariant code motion** (LICM), also called hoisting, moves a
  safe expression to a point executed once before the loop. For a load
  or division, prove it is safe to evaluate there or put it behind the
  original entry test. A conditional use inside the loop may need an
  additional guard. Preserve any observable final value of `t`.
* **Loop strength reduction** recognizes that `i * stride` changes by
  `stride` each time. It can maintain an offset with additions. A pointer
  is another option if the compiler can prove the pointer arithmetic is
  valid. A wrapping 16-bit index or a final increment beyond one-past
  the array can invalidate the pointer rewrite.
* **Induction variable elimination** removes `i` if only the trip count
  is needed. A countdown may be cheaper. Recover the original value at
  every exit if the caller can observe it. A zero stride is legal in the
  indexed loop and makes an end-pointer test unreliable.

These decisions are independent. The compiler might hoist the product,
keep the original index and still win. The [SDCC manual, section 8.1.4](https://sdcc.sourceforge.net/doc/sdccman.pdf#page=114)
also describes the risk that induction variables compete with other
values for registers.

## Inventory

**Present** means a working implementation exists for its intended
purpose. **Partial** means uc80 handles a narrower class or a related
case. **Missing** means I found no general implementation in the active
compiler, its shared AST optimizer or the Z80 peephole passes. Individual
inputs can still produce the desired instructions by another route.
The priority column rates further work on this target.

### Loop analysis and transformation

The reference points are [LLVM's analysis and transformation passes](https://llvm.org/docs/Passes.html),
[loop terminology and canonical forms](https://llvm.org/docs/LoopTerminology.html)
and [GCC's optimization options](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html).
The links in the middle column identify the implementation or the
closest existing facility.

| Technique | uc80 today | Would more help? |
|---|---|---|
| Loop headers, preheaders, back edges and dedicated exits | **Partial** · [Typed loop IR](https://github.com/avwohl/uc_core/blob/main/src/uc_core/loop_ir.py) models a restricted four-block loop. [Resident loops](../src/uc80/resident.py) track multiple exits separately. | **High** · Share facts about entry, exits, `continue` and early return. |
| Single static assignment (SSA) inside loops | **Partial** · [Lowering](../src/uc80/ir_loops.py) models one unsigned state, a counter and pure temporaries. Its current use is feedback shifts. | **High** · Allow several independent values and merge their definitions at branches. |
| Induction variables, trip counts and scalar evolution | **Partial** · [Loop IR](loop_ir.md), [range analysis](../src/uc80/ranges.py) and [unrolling](../src/uc80/ast_opt.py) each recognize selected counters. | **High** · Share a description of a starting value, per-iteration step, width and wrap behavior. Begin with linear changes. |
| Integer invariant detection and hoisting | **Partial** · [LICM](../src/uc80/licm.py) checks local operands, casts, arithmetic, bit operations and constant shifts against a cost threshold. | **High** for chains of pure assignments. A second pass over the same syntax alone will still reject an assigned temporary. |
| Invariant loads and row addresses | **Partial** · [Load motion](licm_load.md) handles selected array elements, row bases and index terms. Calls and unknown stores restrict movement. | **Medium** · Prove which objects a call or store may change. Never speculate an invalid read. |
| Guarded hoisting of division, variable shifts or calls | **Missing** as a general transformation. [Integer LICM](licm.md) excludes these. | **Medium** · Try expensive integer operations first. Preserve zero trips, invalid shift counts and call side effects. |
| Store sinking and promotion of memory to a scalar | **Partial** · [Resident loops](../src/uc80/resident.py) write back modified private locals at exits. | **High** for private accumulators. General memory needs a proof that no intermediate write is observed. |
| Strength reduction of indexed addresses | **Partial** · [Byte loops](../src/uc80/byte_loops.py) handle selected strides and moves. [Address reuse](addr_cse.md) shares addresses within straight-line code. [Index narrowing](narrow_index.md) reduces arithmetic width. | **High** · Carry a changing address across iterations, including word arrays, structure fields and row strides. |
| Redundant counters and final value replacement | **Partial** · [Empty loops and unrolling](../src/uc80/ast_opt.py) can compute the final counter. [Loop registers](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/loop_regs.py) can select `DJNZ`. | **High** when removing a counter frees a register pair. Keep zero and 256 iterations distinct. |
| Loop rotation and first-test removal | **Present** · [Rotation](../src/uc80/looprot.py) moves the repeat test to the bottom. The initial test can disappear when entry is certain. Size mode avoids rotation. | **Medium** · Compare branch cost and duplicated bytes for each loop. |
| Full unrolling and constant substitution | **Present** · [AST unroller](https://github.com/avwohl/uc_core/blob/main/src/uc_core/ast_optimizer.py) considers up to four iterations normally and up to sixteen in speed mode, subject to extra checks. | **Low** for raising limits. Account for live values and the instructions left after folding. |
| Partial unrolling and peeling | **Missing** in general. There are [specialized copy expansions](../src/uc80/peep_flow.py). | **Medium** for removing a first-iteration condition. Runtime remainders and extra exits cost space. |
| Unswitching and splitting | **Missing** in general. Unswitching chooses between two loop bodies once. Splitting separates iteration ranges. | **Medium** for speed. A test saved in every iteration may require duplicating a large body. |
| Loop versioning | **Missing** as a general pass. Select a fast loop after checking stride, overlap or alignment at runtime. | **Low** unless long runs amortize the guard and a second loop fits. |
| Loop idioms and bulk memory operations | **Present** · [Block operations](blockops.md), [fill recognition](fill_idiom.md), [byte transfers](../src/uc80/byte_transfer.py) and [CRC analysis](loop_ir.md). | **Medium** · Match semantics in more source forms. Check overlap, zero length, volatile accesses and exit state. |
| Dead loops and compile-time execution | **Present** for bounded cases · [AST folding](https://github.com/avwohl/uc_core/blob/main/src/uc_core/ast_optimizer.py) and [integer evaluation](https://github.com/avwohl/uc_core/blob/main/src/uc_core/loop_eval.py) handle empty loops and proven computations. | **Medium** · Extend only when all inputs and stores are understood. Keep execution limits and ROM delay semantics. |
| Fusion and distribution | **Missing** in general. Fusion joins loops. Distribution separates work into loops. | **Low initially** · Shared loads can help, but fusion can increase spills. [Dependence checks](https://llvm.org/docs/LoopFusion.html) must rule out changes in read and write order. |
| Interchange, tiling, unroll-and-jam and polyhedral scheduling | **Missing** as general passes. | **Low** · Seek a cheaper address step first. [Affine loop analysis](https://mlir.llvm.org/docs/Dialects/Affine/) is useful for regular nests, but much of this corpus consists of scans and control flow. |
| SIMD vectorization, hardware prefetch and automatic parallelism | **Missing** for the base Z80. | **Defer** · There is no general SIMD unit or conventional parallel execution target here. Use [Z80 block instructions](https://www.zilog.com/docs/z80/um0080.pdf#page=146) where semantics match. |

### Values, memory and branches

The compiler starts with the [shared AST optimizer](https://github.com/avwohl/uc_core/blob/main/src/uc_core/ast_optimizer.py)
and [uc80's target-specific overrides](../src/uc80/ast_opt.py). It
iterates simplifications, then uses additional AST and assembly passes.
[LLVM's pass descriptions](https://llvm.org/docs/Passes.html) distinguish
local simplifications from analyses that combine facts from several
control-flow paths. [MemorySSA](https://llvm.org/docs/MemorySSA.html)
is one way to track which writes can invalidate a load.

| Technique | uc80 today | Would more help? |
|---|---|---|
| Constant folding, algebraic identities and copy propagation | **Present** · The AST passes account for target widths and volatile accesses. [Assembly flow](../src/uc80/peep_flow.py) can reuse copies and constants. | **Low** for more local identities. Cover width changes and preserve floating-point rounding. |
| Common subexpression elimination (CSE) | **Partial** · The AST optimizer reuses selected expressions. [Address CSE](../src/uc80/addrcse.py) shares repeated and neighboring addresses. | **Medium** · Reuse a dominating result after a branch if the inputs are still valid. |
| Global value numbering and partial redundancy elimination | **Missing** in general. [Loop IR](https://github.com/avwohl/uc_core/blob/main/src/uc_core/loop_ir.py) numbers values locally. | **Medium** · Begin with dominated duplicates. Computing an expression on the one path that lacks it can increase code size and live ranges. |
| Sparse conditional constant propagation (SCCP) | **Missing** as a general analysis that propagates constants and discards infeasible edges together. [Known arguments](https://github.com/avwohl/uc_core/blob/main/src/uc_core/known_args.py) already supply useful facts. | **High for size** · Propagate constants, nullness and known comparisons through joins before deleting unused calls. |
| Value ranges, known bits and compare simplification | **Partial** · [Ranges](range_compare.md) and [range division](range_div.md) prove selected bounds and cheaper operations. | **High** · Track facts separately on true and false edges. Use them for byte-wide comparisons and redundant masks. |
| Expression reassociation and straight-line strength reduction | **Partial** · Nested integer constants can fold. [Constant multiplication](../src/uc80/codegen.py) selects shift/add/subtract sequences. | **Medium** · Share related products and offsets when cheaper. Respect integer promotions, overflow and floating-point order. |
| Division by constants and quotient/remainder sharing | **Partial** · [Division pairing](../src/uc80/divmod_pair.py) handles selected word operations and wide pairs. Code generation handles powers of two and several smaller divisors. | **Medium** · Extend to 32-bit operations and safe intervening statements. Cost a multiply-and-shift replacement on the Z80 before using it. |
| Alias, escape and call-effect analysis | **Partial** · [Address-taken analysis](../src/uc80/reglocals_gen.py), [LICM](../src/uc80/licm.py) and [constant pointers](https://github.com/avwohl/uc_core/blob/main/src/uc_core/ptrconst.py) use separate proofs. | **High** · Share facts about private objects and summarize what direct callees may read or write. Fall back conservatively for indirect calls and assembly. |
| Memory value forwarding and dead-store elimination | **Partial** · [Dead locals](../src/uc80/deadstore.py) and [assembly forwarding](../src/uc80/peep_flow.py) remove selected overwritten stores and reloads. | **High** for provably private data. A small per-object write history could support both this and LICM. |
| Scalar replacement of aggregates | **Missing** in general. Fixed fields can already use [direct addresses](https://github.com/avwohl/uc_core/blob/main/src/uc_core/ptrconst.py). | **Medium** · Track fields of nonescaping structures separately. Decline on unions, bytewise access, address escape or visible padding. |
| Dead code, unreachable blocks and dead functions | **Present** · Constant tests, unused locals, [empty calls](https://github.com/avwohl/uc_core/blob/main/src/uc_core/empty_calls.py) and [assembly reachability](../src/uc80/asm_dce.py). | **High** return from better input facts. Repeat reachability after removing calls and before choosing runtime modules. |
| Jump threading, branch folding and switch lowering | **Present** · [Peepholes](https://github.com/avwohl/upeepz80/blob/main/upeepz80/peephole.py), common branch code, compare chains, ranges and [jump tables](../src/uc80/codegen.py). | **Medium** · Use predecessor facts to skip redundant tests. Recheck relative jump distances after layout. |
| If-conversion and branchless selection | **Partial** · [Loop lowering](../src/uc80/ir_loops.py) can encode pure conditional updates. Other code uses flags, carry and masks in selected cases. | **Medium** · Compare expected branch cost against evaluating both alternatives. Never introduce conditional side effects on a new path. |

### Calls, registers and image size

[GCC's interprocedural passes](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)
cover specialization and call effects. [LLVM's code generator](https://llvm.org/docs/CodeGenerator.html)
describes live ranges, register allocation and spills. For a Z80-specific
example, [z88dk's zsdcc changes](https://github.com/z88dk/zsdcc) explain
how knowledge of library register use improves surrounding instructions.

| Technique | uc80 today | Would more help? |
|---|---|---|
| Whole-program analysis and linking | **Present** for C inputs compiled together · [Multi-unit merging](../src/uc80/multi_unit.py) and the [call graph](../src/uc80/codegen.py). No general optimization of opaque object files. | **Low** for a separate link-time IR now. Improve information shared between existing passes first. |
| Inlining and tail calls | **Present** · [Code generation](../src/uc80/codegen.py) handles selected inlining, tail recursion and call/return sequences. Size mode restricts expansion. | **Medium** · Estimate the simplified body after substituting arguments. Preserve recursion, frame and calling-convention rules. |
| Interprocedural constants, dead arguments and indirect-call resolution | **Partial** · [Known arguments](https://github.com/avwohl/uc_core/blob/main/src/uc_core/known_args.py) propagates facts common to all closed callers and can resolve a callback. | **High** for return-value facts and call effects. Preserve externally visible signatures. |
| Function cloning for distinct constant callers | **Missing** as a general pass. | **Medium for speed** · Consider a small clone when a frequent constant argument removes a loop or an indirect call. Charge every extra byte. |
| Register arguments, frame elimination and shared storage | **Present** · [Calling convention](calling_convention.md), [frame elimination](frame_drop.md) and [shared automatics](../src/uc80/codegen.py). | **Medium** · Improve choices at frequently called internal edges. Respect external entries, recursion and interrupts. |
| Register allocation and live-range splitting | **Partial** · [BC and DE](../src/uc80/reglocals.py), [IY](../src/uc80/iyptr.py) and [whole small loops](../src/uc80/resident.py). No general allocation of arbitrary live ranges across the function. | **Highest** · Allocate for a loop or hot region independently of the rest of the function. Restore only values live on each exit. |
| Spill placement, rematerialization and coalescing | **Partial** · Existing passes rename scratch pairs, wrap clobbers, prune saves and eliminate redundant copies. | **High** · Compare reloading a slot with rebuilding a cheap constant or address. Place saves outside repeated paths when legal. |
| Instruction selection and peephole optimization | **Present** · [Typed code generation](../src/uc80/codegen.py), [local rewrites](../src/uc80/peep_local.py), [liveness](../src/uc80/peep_flow.py) and [speed rewrites](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/speed_flow.py). | **Medium** · Choose between a few legal instruction sequences using byte, cycle, register and flag costs. |
| Instruction scheduling and software pipelining | **Missing** as general passes. | **Low** · Expression order that avoids pushing a register pair is more promising than trying to overlap independent instructions on this CPU. |
| Outlining, common tails and identical code folding | **Partial** · [Size outlining](../src/uc80/outline.py) shares straight-line sequences and tails. | **Medium for size** · Measure remaining duplicates. Do not merge distinct function addresses that the program can compare. |
| Library selection and specialization | **Present** · [Literal formats](../src/uc80/small_printf.py), [runtime variants](../src/uc80/runtime.py) and [native math](../src/uc80/native_math.py). | **Medium** · Include all pulled-in helpers and test the CP/M memory limit. Native math can increase an image by several kilobytes. |
| Profile-guided optimization and hot/cold layout | **Missing** as a compiler feedback mode. [Cycle profiling](../bench/early_profile.py) is an external analysis tool. | **Measure first** · Use profiles to decide where to investigate. Never encode program identities, test inputs or measured answers into selection rules. |
| Optimization remarks and validation | **Partial** · Verbose statistics, per-pass controls, emulator checks and [paired measurements](optimization_policy.md). | **High for development** · Add [missed-optimization remarks](https://llvm.org/docs/Remarks.html) with the first blocking fact and estimated cost. Track how often a proposed proof would apply. |

## How to add these without replacing the compiler

Keep the AST for C semantics, source positions, types and whole-program
reasoning. Keep the Z80 passes that know the cost of each instruction.
Expand the existing intermediate representation only around loops and
branches where the compiler needs to follow a value across several
statements. A full conversion to SSA throughout uc80 would be a much
larger project than the first experiments require.

1. **Describe the loop once.** Give each block its predecessors and
   successors. Record definitions, reads, values needed at each exit
   and objects a call or store could modify. Report a reason when a
   jump, alias, volatile access or unsupported operation prevents a proof.
   Start with analysis only and require identical output binaries.
2. **Try two allocations on the same loop.** Compare the existing code
   with one that keeps a counter or cursor for that loop alone. Count
   setup, spills around calls, extra saves and exit repairs. Test zero,
   one and many iterations, both directions, early mismatch, `break`,
   `continue` and return. Inspect `memchr`, `memccpy` and `s_cat` for
   different kinds of register pressure.
3. **Add a separate address recurrence pass.** Recognize
   `base + initial + i * step`, including a step computed at runtime
   that is constant for the loop. Compare rebuilding the address with
   advancing it. If both the original index and the pointer would stay
   live, price both. Try negative and zero steps, aliasing inputs,
   wrapped indexes and non-unit element sizes.
4. **Use the same facts for two further experiments.** First, follow
   reaching definitions to find invariant expressions. Separately,
   propagate constants and intervals along branches and remove dead
   paths. Recheck the call graph after that cleanup. Give each
   transformation its own disable switch and measurement.
5. **Keep speed and size choices independent.** Estimate T-states and
   image bytes separately. Use the normal lowering whenever the proof
   fails or when setup and spills outweigh the predicted benefit.
   The [rejected trials](peer_passes.md#experiments-left-out) include
   useful warnings about promoting a single win into a general policy.

For each change use the [full test procedure](../AGENTS.md) and the
[existing policy](optimization_policy.md). Classify the change before
measuring. A general optimization must reduce the geometric mean by at
least 1% in each preset where it is enabled. A specialized optimization
must save at least 5% on each of three independent non-benchmark programs.
Reject benchmark-specific triggers and any correctness regression.

Coverage matters. With 138 correct programs and all other programs tied,
a general change affecting five programs equally would need about 24.2%
savings on each. With twenty, it needs about 6.7% each. These follow from
`1 − 0.99^(138 / affected)`. This is why I would first investigate a
costly operation that recurs across many programs, even where uc80
already beats its peers.
