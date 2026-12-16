# Which optimizations carried over from uc80 0.10.3?

[Historical Unix comparison](../early_unix.md) · [CRC controls](crc.md) · [Preset comparisons](optimizations.md)

The [application and compiler checks](validation.md) cover a separate
set of 260 imported tests, including the z88dk `charbench` slowdown,
and the CP/M application builds.

The speed gains from 0.10.3 survived the removal of two benchmark-specific
shortcuts. **All 138 passing Unix inputs took the same number of cycles in
speed mode on 0.10.4 as on 0.10.3.** The V7 `exp` output differed from the
host in both presets on all three releases. It remains unscored.

## What changed from 0.10.2 to 0.10.3?

| Comparison set | Faster | Tied | Slower | At least 5% fewer cycles | Geometric mean cycle reduction |
|---|---:|---:|---:|---:|---:|
| All 138 inputs passing the three releases | 70 | 68 | 0 | 28 | 3.99% |
| 111 inputs also passing the full peer comparison | 55 | 56 | 0 | 17 | 3.59% |

These counts compare the speed presets on the same inputs. The size
preset produced the same image lengths for all 138 passing inputs in
0.10.2 and 0.10.3. In 0.10.4, the only change in these lengths was
`colcrt`, which shrank by 74 bytes. Its size build took 3,066,804 cycles
instead of 2,839,835. Each average gives every input equal weight.

## Which rules still apply to Z80 Bench?

* The CP/M startup code no longer looks for `TIMER_START`. It chooses a
  BSS clear from the allocation size, preset and explicit startup options.
* The rule matching a carry variable and a terminal CRC-16 loop in
  CoreMark is gone. The previous unrolled CRC rule also required a
  particular pointer loop. The new rule checks the repeated unsigned
  shift and conditional XOR directly, independent of the input and
  surrounding statements.
* A trace of the byte loop and word field optimizers on all 17 workloads
  in both presets found matches for the three CRCs, indexed byte stores
  in the two sieves and copies in ZX0. The speed build of CoreMark
  triggered the old carry rule in 0.10.3 and triggered none of these
  rules in 0.10.4. Compared with 0.10.3 it took 5.7% more cycles and used
  731 fewer bytes. The other speed timings and all 17 size results held.

These observations concern the tested inputs. The release comparison
measures the combined effect of the compiler and runtime. It cannot
establish the independent benefit of every rule. The Unix inputs did
not exercise the CRC optimization in the [0.9.0 control](crc.md).

## Independent CRC check

The [ModbusMaster header](https://github.com/4-20ma/ModbusMaster/blob/3a05ff87677a9bdd8e027d6906dc05ca15ca8ade/src/util/crc16.h)
provides a serial communications library's CRC-16 update. The
[driver](../../bench/check_modbus.py) uses the unmodified header, starts
at 0xffff and feeds it bytes 0 through 255 four times. It checks the
host result `ecfe`. The reported cycles include startup, the driver
and printing the checksum.

| Build | Cycles | Image bytes |
|---|---:|---:|
| 0.10.3 speed | 831,120 | 1,528 |
| 0.10.4 speed | 303,193 | 2,114 |
| 0.10.4 speed with CRC rules disabled | 831,120 | 1,528 |
| 0.10.3 and 0.10.4 size, each | 842,384 | 1,527 |

The new speed build saved **63.5% of cycles** and used 586 more bytes.
Disabling CRC optimization reversed the gain. This check is separate from
both comparison suites and has no effect on their counts.

## Reproduction

Use the [same setup](../early_unix.md#peers-and-reproduction) and run
`python3 bench/check_modbus.py`. The script verifies the header's SHA-256
before use. Its revision fixes the input for this comparison. CI checks
the checksum in both presets, allowing timings and sizes to change.

For the historical runs, use the `run_release` function in the setup
instructions with `run_release 0.10.2 v0.10.2`,
`run_release 0.10.3 v0.10.3` and `run_release 0.10.4 v0.10.4`. Use a
separate work directory for these CSVs to keep the original peer matrix
unchanged. The values below use the same verified inputs, uc_core 0.5.0,
upeepz80 0.2.8, um80 0.4.4 and z88dk-ticks 2.5. To repeat the CRC control
in an isolated export of 0.10.4, make `try_emit_crc`, `try_emit_crc_rounds`
and `try_emit_unrolled_crc` in `src/uc80/byte_loops.py` return `False`
and run the same driver with that export on `PYTHONPATH`.

## All 139 Unix inputs

The first three columns of results are cycles for the speed preset.
The last three are image bytes for the size preset.

| Input | 0.10.2 cycles | 0.10.3 cycles | 0.10.4 cycles | 0.10.2 bytes | 0.10.3 bytes | 0.10.4 bytes |
|---|---:|---:|---:|---:|---:|---:|
| abs | 20,127 | 20,119 | 20,119 | 1,538 | 1,538 | 1,538 |
| apply | 40,444 | 40,444 | 40,444 | 2,462 | 2,462 | 2,462 |
| asin | 1,494,211 | 1,424,789 | 1,424,789 | 4,987 | 4,987 | 4,987 |
| atan | 819,263 | 740,809 | 740,809 | 3,901 | 3,901 | 3,901 |
| atof | 223,106 | 154,107 | 154,107 | 4,655 | 4,655 | 4,655 |
| atoi | 12,159 | 11,584 | 11,584 | 1,659 | 1,659 | 1,659 |
| atol | 44,331 | 43,810 | 43,810 | 2,332 | 2,332 | 2,332 |
| awk-fields | 1,538,011 | 1,538,011 | 1,538,011 | 7,224 | 7,224 | 7,224 |
| b_char | 81,350 | 81,350 | 81,350 | 253 | 253 | 253 |
| backgammon | 324,641 | 323,157 | 323,157 | 2,401 | 2,401 | 2,401 |
| basename | 6,423 | 6,423 | 6,423 | 418 | 418 | 418 |
| bcd | 544,994 | 544,994 | 544,994 | 939 | 939 | 939 |
| bcmp | 89,667 | 89,659 | 89,659 | 1,679 | 1,679 | 1,679 |
| bzero | 20,792 | 20,792 | 20,792 | 237 | 237 | 237 |
| c_cos | 1,923,859 | 1,678,966 | 1,678,966 | 6,187 | 6,187 | 6,187 |
| c_div | 335,666 | 300,572 | 300,572 | 4,291 | 4,291 | 4,291 |
| c_exp | 2,136,657 | 2,130,805 | 2,130,805 | 5,311 | 5,311 | 5,311 |
| c_log | 1,770,312 | 1,494,811 | 1,494,811 | 5,717 | 5,717 | 5,717 |
| c_sin | 1,923,627 | 1,678,734 | 1,678,734 | 6,183 | 6,183 | 6,183 |
| c_sqrt | 472,084 | 424,161 | 424,161 | 4,288 | 4,288 | 4,288 |
| cabs | 608,845 | 526,036 | 526,036 | 3,975 | 3,975 | 3,975 |
| cal | 132,972 | 132,446 | 132,446 | 3,095 | 3,095 | 3,095 |
| cat | 129,265 | 129,265 | 129,265 | 2,302 | 2,302 | 2,302 |
| cb | 172,091 | 172,091 | 172,091 | 4,053 | 4,053 | 4,053 |
| checkeq | 308,463 | 308,463 | 308,463 | 2,926 | 2,926 | 2,926 |
| chmod | 62,236 | 62,236 | 62,236 | 2,489 | 2,489 | 2,489 |
| cmp | 140,290 | 140,290 | 140,290 | 3,514 | 3,514 | 3,514 |
| col | 260,275 | 260,275 | 260,275 | 3,704 | 3,704 | 3,704 |
| colcrt | 2,120,569 | 2,120,569 | 2,120,569 | 2,870 | 2,870 | 2,796 |
| colrm | 86,835 | 86,835 | 86,835 | 735 | 735 | 735 |
| comm | 133,945 | 133,825 | 133,825 | 2,538 | 2,538 | 2,538 |
| cribbage | 377,106 | 377,106 | 377,106 | 2,344 | 2,344 | 2,344 |
| d_abs | 288,000 | 204,313 | 204,313 | 2,580 | 2,580 | 2,580 |
| d_cnjg | 145,930 | 116,551 | 116,551 | 2,572 | 2,572 | 2,572 |
| d_int | 432,414 | 240,819 | 240,819 | 2,415 | 2,415 | 2,415 |
| d_lg10 | 1,007,151 | 906,307 | 906,307 | 4,141 | 4,141 | 4,141 |
| d_mod | 524,981 | 351,907 | 351,907 | 3,414 | 3,414 | 3,414 |
| d_nint | 418,726 | 265,394 | 265,394 | 3,138 | 3,138 | 3,138 |
| d_prod | 320,561 | 231,060 | 231,060 | 2,447 | 2,447 | 2,447 |
| dd | 58,581 | 58,072 | 58,072 | 2,526 | 2,526 | 2,526 |
| echo | 8,249 | 8,249 | 8,249 | 354 | 354 | 354 |
| ecvt | 177,827 | 168,446 | 168,446 | 5,540 | 5,540 | 5,540 |
| exp | WRONG | WRONG | WRONG | WRONG | WRONG | WRONG |
| expand | 149,017 | 149,017 | 149,017 | 1,199 | 1,199 | 1,199 |
| factor | 129,791 | 129,791 | 129,791 | 2,321 | 2,321 | 2,321 |
| ffs | 123,076 | 123,076 | 123,076 | 1,690 | 1,690 | 1,690 |
| fgets | 118,728 | 118,728 | 118,728 | 466 | 466 | 466 |
| fgrep | 521,822 | 521,822 | 521,822 | 4,744 | 4,744 | 4,744 |
| floor | 167,944 | 155,412 | 155,412 | 4,504 | 4,504 | 4,504 |
| fold | 137,153 | 137,153 | 137,153 | 946 | 946 | 946 |
| fortune | 318,737 | 265,784 | 265,784 | 2,355 | 2,355 | 2,355 |
| fputs | 61,082 | 60,745 | 60,745 | 227 | 227 | 227 |
| getenv | 9,047 | 9,047 | 9,047 | 366 | 366 | 366 |
| getopt | 10,738 | 10,738 | 10,738 | 2,065 | 2,065 | 2,065 |
| gets | 88,037 | 88,037 | 88,037 | 418 | 418 | 418 |
| grep | 726,922 | 726,922 | 726,922 | 5,684 | 5,684 | 5,684 |
| hangman | 343,619 | 340,444 | 340,444 | 6,146 | 6,146 | 6,146 |
| head | 48,851 | 48,851 | 48,851 | 2,182 | 2,182 | 2,182 |
| hypot | 503,678 | 479,607 | 479,607 | 3,784 | 3,784 | 3,784 |
| i_dim | 291,721 | 291,721 | 291,721 | 2,226 | 2,226 | 2,226 |
| i_indx | 133,835 | 133,835 | 133,835 | 1,778 | 1,778 | 1,778 |
| i_mod | 287,149 | 287,149 | 287,149 | 2,326 | 2,326 | 2,326 |
| i_sign | 438,201 | 438,201 | 438,201 | 2,225 | 2,225 | 2,225 |
| icvt | 432,768 | 432,768 | 432,768 | 633 | 633 | 633 |
| index | 25,712 | 25,224 | 25,224 | 1,589 | 1,589 | 1,589 |
| inet_addr | 75,023 | 74,582 | 74,582 | 2,405 | 2,405 | 2,405 |
| inet_lnaof | 38,914 | 38,277 | 38,277 | 1,621 | 1,621 | 1,621 |
| inet_makeaddr | 49,874 | 49,285 | 49,285 | 1,695 | 1,695 | 1,695 |
| inet_netof | 36,669 | 36,032 | 36,032 | 1,629 | 1,629 | 1,629 |
| inet_network | 80,598 | 80,157 | 80,157 | 2,228 | 2,228 | 2,228 |
| inet_ntoa | 70,888 | 70,407 | 70,407 | 1,694 | 1,694 | 1,694 |
| j0 | 973,846 | 885,308 | 885,308 | 6,449 | 6,449 | 6,449 |
| j1 | 994,543 | 907,119 | 907,119 | 6,555 | 6,555 | 6,555 |
| join | 235,252 | 235,252 | 235,252 | 3,968 | 3,968 | 3,968 |
| l3 | 29,998 | 29,998 | 29,998 | 258 | 258 | 258 |
| log | 770,825 | 670,854 | 670,854 | 4,339 | 4,339 | 4,339 |
| look | 88,344 | 88,344 | 88,344 | 2,776 | 2,776 | 2,776 |
| ls-mode | 194,783 | 194,783 | 194,783 | 313 | 313 | 313 |
| make-suffix | 16,915 | 16,014 | 16,014 | 388 | 388 | 388 |
| memccpy | 55,262 | 55,262 | 55,262 | 335 | 335 | 335 |
| memchr | 65,042 | 64,874 | 64,874 | 1,642 | 1,642 | 1,642 |
| memcmp | 95,578 | 95,570 | 95,570 | 1,691 | 1,691 | 1,691 |
| memcpy | 48,038 | 48,038 | 48,038 | 306 | 306 | 306 |
| memset | 48,442 | 48,442 | 48,442 | 263 | 263 | 263 |
| mktemp | 12,899 | 12,827 | 12,827 | 337 | 337 | 337 |
| number | 103,644 | 103,644 | 103,644 | 5,653 | 5,653 | 5,653 |
| od | 665,535 | 665,535 | 665,535 | 3,756 | 3,756 | 3,756 |
| pow | 2,615,383 | 2,378,916 | 2,378,916 | 4,672 | 4,672 | 4,672 |
| pow_di | 475,968 | 460,350 | 460,350 | 2,979 | 2,979 | 2,979 |
| pow_ii | 395,293 | 395,293 | 395,293 | 2,356 | 2,356 | 2,356 |
| pow_zi | 297,194 | 257,658 | 257,658 | 3,353 | 3,353 | 3,353 |
| printenv | 5,315 | 5,315 | 5,315 | 415 | 415 | 415 |
| ptx | 75,283 | 75,283 | 75,283 | 2,031 | 2,031 | 2,031 |
| puts | 34,012 | 33,759 | 33,759 | 221 | 221 | 221 |
| qsort | 176,852 | 176,852 | 176,852 | 1,291 | 1,291 | 1,291 |
| quiz | 104,509 | 103,552 | 103,552 | 2,091 | 2,091 | 2,091 |
| rand | 280,142 | 279,342 | 279,342 | 1,636 | 1,636 | 1,636 |
| rdwr | 136,243 | 136,115 | 136,115 | 523 | 523 | 523 |
| refer-shell | 444,641 | 438,161 | 438,161 | 430 | 430 | 430 |
| rev | 240,120 | 240,120 | 240,120 | 2,259 | 2,259 | 2,259 |
| rindex | 42,862 | 42,374 | 42,374 | 1,597 | 1,597 | 1,597 |
| s_cat | 101,517 | 100,776 | 100,776 | 550 | 550 | 550 |
| s_cmp | 56,980 | 56,980 | 56,980 | 1,749 | 1,749 | 1,749 |
| s_copy | 86,314 | 86,314 | 86,314 | 341 | 341 | 341 |
| sh-glob | 166,465 | 166,465 | 166,465 | 2,021 | 2,021 | 2,021 |
| sin | 817,683 | 733,720 | 733,720 | 5,555 | 5,555 | 5,555 |
| sinh | 1,560,328 | 1,294,119 | 1,294,119 | 5,093 | 5,093 | 5,093 |
| soelim | 143,748 | 143,748 | 143,748 | 2,599 | 2,599 | 2,599 |
| sort-lines | 403,488 | 403,488 | 403,488 | 1,866 | 1,866 | 1,866 |
| spell | 51,164 | 51,164 | 51,164 | 1,782 | 1,782 | 1,782 |
| split | 42,084 | 42,084 | 42,084 | 1,092 | 1,092 | 1,092 |
| sqrt | 897,750 | 725,541 | 725,541 | 4,275 | 4,275 | 4,275 |
| strcat | 41,776 | 41,776 | 41,776 | 296 | 296 | 296 |
| strcmp | 53,298 | 53,290 | 53,290 | 1,661 | 1,661 | 1,661 |
| strcpy | 38,104 | 38,104 | 38,104 | 285 | 285 | 285 |
| strcspn | 125,272 | 125,264 | 125,264 | 1,637 | 1,637 | 1,637 |
| strlen | 29,234 | 29,226 | 29,226 | 1,578 | 1,578 | 1,578 |
| strncat | 36,906 | 36,906 | 36,906 | 335 | 335 | 335 |
| strncmp | 99,998 | 99,990 | 99,990 | 1,712 | 1,712 | 1,712 |
| strncpy | 56,196 | 56,196 | 56,196 | 357 | 357 | 357 |
| strpbrk | 102,242 | 102,074 | 102,074 | 1,621 | 1,621 | 1,621 |
| strspn | 155,247 | 155,239 | 155,239 | 1,646 | 1,646 | 1,646 |
| strtok | 25,270 | 25,270 | 25,270 | 333 | 333 | 333 |
| sum | 343,815 | 343,807 | 343,807 | 3,359 | 3,359 | 3,359 |
| swab | 111,244 | 111,244 | 111,244 | 312 | 312 | 312 |
| tan | 798,753 | 744,194 | 744,194 | 5,436 | 5,436 | 5,436 |
| tanh | 2,272,295 | 2,225,224 | 2,225,224 | 5,153 | 5,153 | 5,153 |
| timezone | 69,572 | 69,540 | 69,540 | 2,053 | 2,053 | 2,053 |
| tr | 340,043 | 340,043 | 340,043 | 1,565 | 1,565 | 1,565 |
| tsort | 89,458 | 89,458 | 89,458 | 2,869 | 2,869 | 2,869 |
| unexpand | 217,922 | 217,922 | 217,922 | 2,399 | 2,399 | 2,399 |
| uniq | 197,020 | 197,020 | 197,020 | 2,528 | 2,528 | 2,528 |
| units-hash | 57,600 | 57,600 | 57,600 | 1,798 | 1,798 | 1,798 |
| uucp | 42,995 | 42,947 | 42,947 | 659 | 659 | 659 |
| uudecode | 72,513 | 72,513 | 72,513 | 713 | 713 | 713 |
| uuencode | 516,252 | 516,244 | 516,244 | 2,868 | 2,868 | 2,868 |
| wc | 229,098 | 229,098 | 229,098 | 3,302 | 3,302 | 3,302 |
| what | 79,192 | 79,192 | 79,192 | 868 | 868 | 868 |
| wump | 188,145 | 188,145 | 188,145 | 2,017 | 2,017 | 2,017 |
