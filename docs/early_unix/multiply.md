# How much smaller is multiplication?

In uc80 0.10.4 the size preset saves **48 bytes in the multiply routine**
and up to **127 more bytes in helpers**. The 24-bit significand product
itself shrinks **35.6%**. This is the `compact-fmul` comparison in the
[individual checks](retention.md). It changes floating-point multiplication
only. Integer multiplication and the speed preset have separate implementations.

| What is measured | Compact off | Compact on | Bytes saved | Reduction |
|---|---:|---:|---:|---:|
| Significand product inside `__fmul` | 135 | 87 | 48 | 35.6% |
| Entire `__fmul` routine in `sin` | 392 | 344 | 48 | 12.2% |
| Routine plus both removed helpers in `sin` | 519 | 344 | 175 | 33.7% |
| Complete `sin` image | 5,730 | 5,555 | 175 | 3.1% |
| Complete `atof` image | 4,752 | 4,655 | 97 | 2.0% |

The first three rows overlap. The [ordinary product](../../src/uc80/lib/rt/rt_fmul.mac)
calls `__mul16_32` four times. The [compact product](../../src/uc80/lib/rt_alt/rt_fmul_product.mac)
uses a shift-and-add loop instead. The linker can then omit `__mul16_32`
(49 bytes) and, when nothing else needs it, `__mul8x16` (78 bytes).

## How often does compact floating-point multiplication help?

All 139 Unix inputs ran on both sides. The known `exp` mismatch has no
score. Of the 138 correct pairs, **32 linked `__fmul`**. All 32 got
smaller. The other 106 executables were byte-for-byte identical.

* 31 saved 175 bytes each. `atof` still needed `__mul8x16` and saved 97.
* Among the 32 users, image size fell **4.00%** by geometric mean.
  Six images shrank at least 5%. Execution cost rose **66.4%** by
  geometric mean. 31 took more cycles and `hangman` tied.
* Across all 138 correct pairs, image size fell **0.942%** by geometric
  mean. That falls short of the [1% general rule](../optimization_policy.md).

These figures answer different questions. The routine size measures the
implementation. The change in a linked program includes shared helpers.
The full-suite average also reflects how often programs use the operation.
The 32-program result is useful evidence for a size-conscious user of
floating point. It does not change the preselected denominator for this
audit.

## What about integer multiplication?

The two integer controls are separate. Assembling the
[ordinary](../../src/uc80/lib/rt/) and [compact](../../src/uc80/lib/rt_alt/)
modules individually gives these code segment lengths before linking,
excluding any other routines they call.

| Routine | Ordinary | Compact | Saved | Reduction |
|---|---:|---:|---:|---:|
| `__mul32` | 111 | 65 | 46 | 41.4% |
| `__mul64` | 223 | 108 | 115 | 51.6% |

In the 32-bit comparison, seven correct programs saved 180 to 195 bytes
each. For example, `rand` saved 46 bytes in `__mul32` and dropped three
helpers totaling 143 bytes. Across the seven programs, images were 7.12%
smaller and cycles rose 58.5% by geometric mean. The image reduction
across all 138 was 0.374%. No size build linked `__mul64`, so this run
cannot show its impact on applications.

```sh
for bits in 32 64
do
    for runtime in rt rt_alt
    do
        um80 "src/uc80/lib/$runtime/rt_mul$bits.mac" \
            -o "bench/_work/early/${runtime}_mul$bits.rel"
    done
done
```

## Reproduce the floating-point measurement

Run `python3 bench/retention.py on compact-fmul` using the
[test setup](../optimization_policy.md#checking-a-new-decision).
Inspect the link maps and reassemble the unchanged compiler output.

```sh
for control in on compact-fmul
do
    dir=bench/_work/early/builds/sin/policy-$control/size
    um80 "$dir/prog.mac" -o "$dir/check.rel" -l "$dir/check.lst"
    cmp "$dir/prog.rel" "$dir/check.rel"
    sort "$dir/prog.sym"
done
```

In the assembly listing, subtract the address at `__fmul_man` from the
address at `__fmul_man_norm`. In `sin` the ordinary range is
`0934–09BB` and the compact range is `0843–089A` (hex, end excluded).
For the full routine, count from `__fmul` through the final `RET` in
`__fmul_expinc`. Follow helper symbols in the sorted link map. A gap
between public symbols can contain unrelated local code, so verify the
actual routine boundaries against the listing.

All 64 reassembled objects matched the measured objects. Outlining varies
by program. The full routine ranged from 392 to 442 bytes without the
compact product and 344 to 394 bytes with it. In every pair the product
went from 135 to 87 bytes and the full routine shrank by exactly 48.
