# Internal optimization switches for compiler tests

uc80 accepts these switches but omits them from ordinary help and
the usage synopsis. Use them to reproduce an optimization trial, compare
generated assembly or narrow down a compiler regression. For normal
builds see the [public options](compiler_options.md#optimization-presets).

The [parser](../src/uc80/main.py) keeps the test options out of public
help. The [adoption review](adoption.md) covers the restored controls.

For a comparison keep all other flags and inputs fixed. See the
[retention policy](optimization_policy.md), [preset audit](speed_review.md) and
[local loads and table lookups](slot_optimization.md).
Other examples include [local value reuse](local_values.md), [library calls](libc_registers.md),
[register exchanges](stack_exchange.md),
[shared instruction sequences](outline_merge.md),
[constant operands](constant_reuse.md),
[branch folding](branch_folding.md),
[register pairs](pair_copy.md) and
[byte loads](byte_forward.md).
The [audit](../bench/retention.py) changes one decision per compiler copy.

## Public controls with related effects

The public interface retains speed and size selection, debugging,
separate compilation, data layout and calling conventions. The latter
two can affect compatibility with separately assembled code.

### CRC tables

Use the [public option](compiler_options.md#optional-crc-tables)
`--crc-tables` with `--opt-code-speed`. Both presets use
`--no-crc-tables` by default. The internal switches below can disable
all or part of the transformation after you request it.

### Debugging

| Option | Reason to use it |
|---|---|
| `-O0`, `--no-optimize` | Two names for one setting. Bypass the final peephole optimizer, the two presets and some other passes. The earlier syntax-tree optimizer, inlining and constant propagation have their own guards and can still run. |
| `--optnone NAMES` | Isolate particular functions or use `all`. Protects calls, the IX frame and function code when tracking a miscompile or debugging. See [function controls](optnone.md). |

### Separate compilation and interoperability

| Option | Reason to use it |
|---|---|
| `--no-whole-program` | Other objects can reference public functions. Restrict whole-program assumptions and link the runtime and startup separately. |
| `--no-register-cc` | Use the stack convention for arguments when required by other code. |
| `--no-regcall` | Ignore the explicit register convention for named external functions. Caller and callee must agree. |
| `--no-module-bss` | Put zero-initialized module data in the linked image when the separate-link setup cannot clear a module's BSS. |

Options such as `--no-embed-runtime`, `--no-embed-startup`, `--isr-safe`,
`--printf` and `--scanf` may change code size too. They specify linkage,
interrupt safety or available library features and are outside the count.

## Opt-in experiments

Both presets enable byte extraction. Speed mode also enables loop
evaluation and resident loops. The three experiments at the end of
the table start off. For each pair, the last option takes precedence.

| Enable | Disable | What the experiment tries to do |
|---|---|---|
| `--byte-extract` | `--no-byte-extract` | Load one byte of a larger integer for constant shifts and masks. |
| `--loop-eval` | `--no-loop-eval` | Evaluate bounded standalone loops at compile time in speed mode. Direct call evaluation is separate. |
| `--resident-loops` | `--no-resident-loops` | Keep a complete small loop in registers in speed mode. |
| `--crc-stream` | `--no-crc-stream` | Combine an outer byte loop and CRC feedback. The inner loop analysis has its own control. |
| `--byte-shift-xor` | `--no-byte-shift-xor` | Use the carry from doubling a byte to conditionally XOR a polynomial. |
| `--byte-stores` | `--no-byte-stores` | Recognize certain indexed fills or strided byte stores. |

## Arguments that all calls share

Both presets enable `--known-args`.
This option lets the compiler replace a parameter with the value that
all direct calls supply. Use `--no-known-args` to disable it. The last
explicit option takes precedence. The [audit](speed_review.md) reports
both presets separately.

## Runtime and loop overrides

| Option | Reason it exists |
|---|---|
| `--size-helpers` | Allow smaller, slower multiply and divide routines in more places, including loops. Size mode enables this by default. Use `--no-size-helpers` to disable it. |
| `--fast-bss-clear` | Allow a push-based startup fill for at least 6,000 BSS bytes. The normal embedded startup is small. |
| `--no-fast-bss-clear` | Select the legacy slow startup and clear shared automatic storage. This differs from simply omitting the positive flag. |
| `--empty-loop-fold` | Let ROM and freestanding builds replace empty counted loops with their final counter values. These builds normally preserve possible timing delays. |
| `--no-empty-loop-fold` | Preserve empty counted loops. Also suppresses both direct call evaluation and standalone loop evaluation, so this is a poor way to measure any one of them. |

## Pass controls

These switches disable particular code generation choices or sets of
choices. They can isolate a compiler bug or reproduce a comparison.
Some also suppress dependent passes. A test of one switch only measures
an individual rule when the compiler holds the other decisions fixed.

### Controls for restored passes

| Disable | Preset | Effect of the switch |
|---|---|---|
| `--no-joint-ir` | Both | Skip the search for cheaper instruction operands and registers. |
| `--no-partial-ir` | Both | Skip register allocation for part of a local variable's lifetime. |
| `--no-index` | Both | Skip division and remainder folding for constant sizes in indices. |
| `--no-fast-pairs` | Speed | Skip the extra register pair rewrites. |
| `--no-unroll-copy` | Speed | Keep repeated block copies as LDIR. |
| `--no-speed-unroll` | Speed | Restore the ordinary trip count and code growth limits for loops. |
| `--no-rotate-speed` | Speed | Use the usual loop rotation limits. |
| `--no-avoid-rotation` | Size | Allow ordinary loop rotation. |
| `--no-fast-div16` | Speed | Use the ordinary 16-bit divider. |
| `--no-fast-unpack` | Speed | Use the ordinary floating-point unpack routine. |
| `--no-fast-fsub` | Speed | Restore the temporary operand after subtraction. |
| `--no-float-compare` | Speed | Compare zero and positive powers of two with the general routine. |
| `--no-compact-fcmp` | Size | Use the ordinary floating-point comparison routine. |

### Other controls in the preset audit

| Option | What it disables |
|---|---|
| `--no-small-printf` | The small console formatter for simple literal formats in either preset. |
| `--no-call-eval` | Compile-time evaluation of direct calls on known integer and array inputs in either preset. |
| `--no-literal-output` | Replacement of short string calls in both presets with character writes. |
| `--no-native-math` | Speed-mode translation of math bytecode into native Z80 code. |
| `--no-scan-loops` | Speed-mode byte searches using register state or block scans. |
| `--no-byte-transfer` | Speed-mode block copies and fills controlled by pre-decremented counters. |
| `--no-loop-ir` | Disable optional CRC tables for counted inner loops, regardless of option order. |
| `--no-loop-ir-regs` | Skip register allocation after a table lookup replaces an integer loop. The lookup stays in place. |
| `--no-dead-slot-loads` | Removal of unused loads from stack slots and shared automatic storage in both presets. |
| `--no-local-values` | Reuse of register values to avoid repeated reads and calculations in both presets. |
| `--no-libc-regs` | Register arguments for direct calls to CP/M library routines in both presets. |
| `--no-stack-exchange` | Use of EX DE,HL to replace stack saves and restores in both presets. |
| `--no-outline-merge` | Selection of longer or overlapping sequences to replace existing calls in size mode. The initial search still runs. |
| `--no-constant-reuse` | Use of known register bytes in place of immediate operands in both presets. The compiler can still remove redundant loads. |
| `--no-branch-fold` | Reversal of a condition that skips a jump or return in both presets. Loop rotation still runs. |
| `--no-pair-copy` | Direct use of the source register pair in place of two byte copies in both presets. Byte copy propagation still runs. |
| `--no-byte-forward` | Reuse of a register byte from an earlier load or store in both presets. Word forwarding and local value numbering still run. |
| `--no-invariant-load` | Movement of a larger expression that includes an unchanged array element out of a loop in speed mode. |
| `--no-string-length` | Reuse of a string length in a loop when the input cannot change in speed mode. |
| `--no-square-step` | Addition to calculate the next square of an integer loop counter in speed mode. |
| `--no-row-reuse` | Reuse of addresses for adjacent rows of a variable-length array in speed mode. |
| `--no-array-sum` | Register allocation and address updates for integer array sums and differences in speed mode. |
| `--no-qsort-wr` | The 16-bit sort with a register comparator in either preset. |

The other six audited decisions are repeated-block outlining, compact
floating-point multiplication, fast floating-point addition, division
and multiplication, and integer-to-float conversion. The
[isolated controls](../bench/retention.py) show how to measure those
without adding more user options.

### Program analysis and control flow

| Option | What it keeps or prevents |
|---|---|
| `--no-ast-optimize` | Skip the expression and statement optimizer and passes that depend on it. |
| `--no-dead-elimination` | Keep functions the compiler believes unreachable. |
| `--no-asm-dce` | Keep assembly code otherwise removed as unreachable or unreferenced. |
| `--no-inlining` | Preserve calls instead of expanding small functions at call sites. |
| `--no-const-propagation` | Stop propagating constants between functions. |
| `--no-discard-comma` | Compute the value of the right operand of a discarded comma expression. |
| `--no-branch-merge` | Keep duplicate instructions in both branches of a conditional. |
| `--no-empty-call` | Retain calls to empty functions with side-effect-free arguments. |
| `--no-dead-test` | Keep empty conditionals with side-effect-free tests. |
| `--no-dead-store` | Preserve stores to unread locals or overwritten values. |

### Loops and memory

| Option | What it keeps or prevents |
|---|---|
| `--no-licm` | Recompute loop-invariant integer expressions inside the loop. |
| `--no-licm-load` | Keep invariant loads and row-address calculations inside loops. |
| `--no-loop-unroll` | Preserve small counted loops. |
| `--no-loop-rotate` | Keep the loop condition at the top. |
| `--no-for-entry` | Retain even a provably successful first loop test. |
| `--no-fill-idiom` | Preserve loops that fill byte arrays with a constant. |
| `--no-blockops` | Leave constant-size memcpy and memset calls to the library. |
| `--no-shared-storage` | Give nonrecursive functions separate local storage. Useful when investigating overlapping lifetimes. |
| `--no-skip-auto-clear` | Clear shared automatic storage during startup. |
| `--no-direct-pointers` | Keep indirection through constant-address pointers. |
| `--no-ptr-const` | Preserve static pointers that always name one object. |
| `--no-addr-cse` | Recompute repeated array element addresses. |
| `--no-narrow-index` | Calculate wide array indexes at full width. |
| `--no-chain-store` | Preserve chains of assignments of a constant. |
| `--no-const-store` | Keep stack operations when storing function or string addresses. |
| `--no-be16` | Read big-endian words by combining two individual bytes. |

### Registers, frames and local instruction selection

| Option | What it keeps or prevents |
|---|---|
| `--no-register-locals` | Keep locals in memory. |
| `--no-byte-regs` | Restrict the registers available for byte locals. |
| `--no-rl-addr-taken` | Avoid register locals in functions whose addresses are taken. |
| `--no-param-reg` | Keep byte parameters in memory across labels. |
| `--no-frame-drop` | Keep the stack frame after its slots become unused. |
| `--no-slot-fold` | Retain indirect local-slot accesses and assume calls return. |
| `--no-flow-opt` | Skip removal of register writes and copies based on liveness. |
| `--no-call-reads` | Assume a call can read all registers. |
| `--no-peep-pairs` | Keep copies between register pairs. |
| `--no-pair-cmp` | Copy a pair into HL for compares and indexes. |
| `--no-cmp-mem` | Keep save and restore instructions around comparisons with memory. |
| `--no-hl-reuse` | Recompute an address or sum already held in HL. |
| `--no-ex-load` | Preserve the load into HL followed by exchange with DE. |
| `--no-byte-cse` | Recompute a byte expression already in A on entry to a label. |
| `--no-a-mem` | Reload memory even when A still holds the value. |
| `--no-zero-xor` | Keep a load of zero into A. |
| `--no-dead-alu` | Keep arithmetic on A whose result is unused. |
| `--no-pop-cleanup` | Adjust the stack with increments instead of popping into a free register pair. |
| `--no-ret-jump` | Keep jumps to return instructions. |
| `--no-cp-zero` | Keep comparisons against zero before conditional jumps. |
| `--no-char-noext` | Extend character results in the callee. |
| `--no-char-ret-mask` | Ignore masks as evidence that a caller needs only a byte result. |
| `--no-byte-tern` | Evaluate narrow conditional results through HL. |

### Arithmetic and comparisons

| Option | What it keeps or prevents |
|---|---|
| `--no-range-div` | Divide at runtime even when the dividend range determines the result. |
| `--no-range-byte-cmp` | Compare byte-range loop counters as words. |
| `--no-range-cmp` | Keep signed comparisons of nonnegative loop counters. |
| `--no-sign-one` | Use general signed comparisons for tests against 0 or 1. |
| `--no-div32w` | Keep general 32-bit unsigned division for word-sized divisors. |
| `--no-div16b` | Keep 16-bit division for byte-sized constant divisors. |
| `--no-div16-compact` | Retain the older divide helper for large divisors. |
| `--no-divmod-pair` | Calculate quotient and remainder separately. |
| `--no-sdivmod-merge` | Keep separate signed divide and remainder routines. |
| `--no-mul8x16` | Use full multiplication even when one operand fits a byte. |
| `--no-mul16c` | Avoid the compact multiply helper for simple programs. |
| `--no-mul16c-loop` | Avoid the compact multiply helper inside loops with calls. |
| `--no-byte-shl` | Use a word shift even for byte results. |
| `--no-shl-inline` | Use a library call for a variable shift of 1. |
| `--no-shr32-loop` | Use the faster helper for variable 32-bit right shifts. |
| `--no-rt-shortcuts` | Suppress early exits in embedded arithmetic routines. |

### Library calls

| Option | What it keeps or prevents |
|---|---|
| `--no-void-putchar` | Call ordinary putchar when its result is discarded. |
| `--no-printf-to-putchar` | Keep single-character printf calls. |
| `--no-drop-printf-tables` | Keep dispatch tables even in programs without printf. |
| `--no-printf-literal-union` | Include every conversion for a dynamic format instead of inferring a set from literal strings. |
| `--no-puts-small` | Call ordinary puts with a frame. |
| `--no-qsort-small` | Use general sorting for small arrays. |

## Implementation notes

- [Register locals](register_locals.md)
- [Address CSE](addr_cse.md)
- [Dead locals](dead_store.md)
- [Inline block operations](blockops.md)
- [Pair peephole rules](peephole_pairs.md)
- [Loop-invariant code motion](licm.md)
- [Value ranges](range_compare.md)
- [Index narrowing](narrow_index.md)
- [Family J passes](family_j.md)
- [Family K step 1](k1_link_size.md)
- [Family L step LA](family_l.md)
- [Family L step LB](family_l.md)
- [Family K step 2](k2_code_size.md)
