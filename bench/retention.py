"""Measure one optimization at a time in isolated copies of the compiler."""

import argparse
import csv
import hashlib
import importlib.util
import io
import json
import os
import subprocess
import tarfile
import tempfile
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

import check_loop_ir
import check_modbus
import early
from early_unix.ports import Case, sources

SOURCE = early.BENCH.parent / "src" / "uc80"
WORK = early.ROOT / "retention"
MODES = ("speed", "size")
FIELDS = (*early.FIELDS, "binary", "output")


@dataclass(frozen=True)
class Control:
    module: str
    before: str
    after: str
    category: str = "specialized"
    modes: tuple = ("speed",)
    publication: str = ""

    def edit(self, text):
        if text.count(self.before) != 1:
            raise ValueError(f"review control in {self.module}: {self.before}")
        return text.replace(self.before, self.after)


def bypass(module, signature, result="False", modes=("speed",)):
    head = f"def {signature}:\n"
    return Control(module, head, head + f"    return {result}\n", modes=modes)


def loops(name, modes=("speed",)):
    return bypass("byte_loops", f"try_emit_{name}(gen, stmt)", modes=modes)


def general(module, before, after, mode="speed"):
    return Control(module, before, after, "general", (mode,))


# Each control changes one decision. Keep selection and classification explicit
# so adding a pass or changing a guard requires reviewing the experiment.
CONTROLS = {
    "crc-stream": loops("crc", MODES),
    "crc-counted": loops("crc_rounds"),
    "crc-unrolled": bypass("byte_loops", "try_emit_unrolled_crc(gen, items, start)"),
    "byte-stores": loops("store", MODES),
    "byte-copy": loops("copy", MODES),
    "reader-copy": loops("reader_copy"),
    "byte-range": loops("byte_range"),
    "stride": loops("stride"),
    "indexed-move": loops("indexed_move"),
    "difference": loops("difference"),
    "equal-prefix": bypass("byte_loops", "try_skip_equal_prefix(gen, stmt)"),
    "word-fields": bypass("word_updates", "emit(gen, stmt)"),
    "unsigned-updates": bypass("unsigned_updates", "simplify(items, start, word)", "None"),
    "loop-registers": bypass("loop_regs", "promote(lines, slots)", "lines"),
    "leaf": bypass("speed_flow", "_leaf(lines, w, i)", "None"),
    "count": bypass("speed_flow", "_count(lines, w, refs, i)", "None"),
    "reuse-address": bypass("speed_flow", "_reuse_address(lines, w, i)", "None"),
    "word-mutators": bypass("speed_flow", "_word_mutators(lines, w)", "{}"),
    "carry-pointer": bypass("peep_flow", "_carry_pointer(rs: list[_R]) -> bool"),
    "unroll-copy": bypass("peep_flow", "_unroll_copy(rs: list[_R]) -> bool"),
    "fast-pairs": general("peep_flow", "or _fast_pairs(rs)", "or False"),
    "stack-copies": general("main", "peep_local.FAST_STACK_COPIES = gen.optimize_code_speed",
                            "peep_local.FAST_STACK_COPIES = False"),
    "speed-unroll": general("main", "ast_opt.speed_unroll = args.opt_code_speed",
                            "ast_opt.speed_unroll = False"),
    "loop-parameters": general("codegen", "if (self.speed_specialization and", "if (False and"),
    "tail-calls": general("codegen", "self._expose_tail_self_calls(func, name)", "pass"),
    "rotate-speed": general("main", "looprot.rotate(c, speed=gen.optimize_code_speed",
                            "looprot.rotate(c, speed=False"),
    "outline-blocks": general("outline", "blocks = pick_blocks(lines[:end], frozen, merge=merge)",
                              "blocks = []", "size"),
    "outline-tails": general("outline", "tails = pick_blocks(lines[:end], frozen, tails=True)",
                             "tails = []", "size"),
    "avoid-inline": general("main", "enable_inlining = enable_inlining and not optimize_code_size",
                            "pass", "size"),
    "avoid-rotation": general("main", "and not args.no_optimize and not optimize_code_size:",
                              "and not args.no_optimize:", "size"),
    "size-helpers": general("main", "gen.size_helpers = args.size_helpers or optimize_code_size",
                            "gen.size_helpers = args.size_helpers", "size"),
    "small-startup": general("main", "args.fast_bss_clear or not optimize_code_size",
                             "True", "size"),
    "fast-div16": general("runtime", "if fast_arithmetic and fast_div16:", "if False:"),
    "fast-fadd": general("runtime", 'fadd = lib.get_function("__fadd")', "fadd = None"),
    "fast-fdiv": general("runtime", 'fdiv = lib.get_function("__fdiv")', "fdiv = None"),
    "int-to-float": general("runtime", 'alternatives.append("rt_int_to_float.mac")', "pass"),
    "compact-mul32": general("runtime", '"rt_mul32.mac", "rt_div32.mac"', '"rt_div32.mac"', "size"),
    "compact-mul64": general("runtime", '"rt_mul64.mac", "rt_div64.mac"', '"rt_div64.mac"', "size"),
    "compact-div64": general("runtime", '"rt_mul64.mac", "rt_div64.mac"', '"rt_mul64.mac"', "size"),
    "compact-fcmp": general("runtime", '"rt_div64.mac", "rt_fcmp.mac"', '"rt_div64.mac"', "size"),
    "compact-div32": general("runtime", '"rt_div32.mac", "rt_sdivmod32.mac"',
                             '"rt_sdivmod32.mac"', "size"),
    "compact-sdivmod32": general("runtime", '"rt_div32.mac", "rt_sdivmod32.mac"',
                                '"rt_div32.mac"', "size"),
    "compact-fmul": general("runtime", "if compact_arithmetic or fast_arithmetic:",
                            "if fast_arithmetic:", "size"),
    "fast-startup": general("main", "args.fast_bss_clear or not optimize_code_size",
                            "args.fast_bss_clear"),
    "fast-mul64": general("runtime", 'mul64 = lib.get_function("__mul64")', "mul64 = None"),
    "fast-fsub": general("codegen", 'runtime = "__fsub_fast"', "pass"),
    "fast-unpack": general("runtime", '"rt_int_to_float.mac", "rt_funpack.mac"',
                          '"rt_int_to_float.mac"'),
    "wide-divmod": Control("codegen", "wide=self.fast_embedded_runtime)", "wide=False)"),
    "widen-word": Control("codegen", "and self._gen_widening_word_product(expr.left, expr.right)",
                          "and False"),
    "float-square": Control("codegen", "self.fast_embedded_runtime and not self.isr_safe and not self.has_mac_files",
                            "False"),
    "float-unit": Control("codegen", "self._normal_float_literal(factor) == 1 and", "False and"),
    "float-compare": Control("codegen", "and self._gen_float_compare_constant(expr, op, branch)",
                             "and False"),
    "mul-pages": Control("codegen", "len(self._loop_stmts) >= 2 and cycles >= 160", "False"),
    "bit-field": Control("codegen", "self.optimize_code_speed and not used and d and", "False and"),
    "adjusted-return": Control("codegen", "and self._gen_adjusted_byte_return(func.body, return_type)",
                               "and False"),
    "mask-return": Control("codegen", "if not self._gen_byte_mask_return(value):", "if True:"),
    "early-return": general("codegen", "body = self._place_early_return_last(body)", "pass"),
    "narrow-bitwise": Control("codegen", "and self._gen_narrow_bitwise_16(expr, op)",
                              "and False", modes=MODES),
    "literal-division": Control("main", "gen.fold_float_division = not args.no_optimize",
                                "gen.fold_float_division = False", "general", MODES),
}
RELEASE_CONTROLS = tuple(CONTROLS)
CONTROLS["loop-ir"] = Control("main", "gen.loop_ir = gen.optimize_code_speed and not args.no_loop_ir",
                              "gen.loop_ir = False")
CONTROLS["crc-tables"] = Control("main", "args.crc_tables", "False")

PEER_CONTROLS = {
    "loop-eval": general("main", "not args.no_loop_eval", "False"),
    "byte-transfer": Control("main", "gen.byte_transfer = gen.optimize_code_speed and not args.no_byte_transfer",
                             "gen.byte_transfer = False"),
    "small-printf": Control("main", "not args.no_small_printf", "False", "general", MODES),
}
CONTROLS.update(PEER_CONTROLS)

PASS_CONTROLS = {
    "resident-loops": general("main", "not args.no_resident_loops", "False"),
    "known-args": Control("main", "not args.no_known_args", "False", "general", MODES),
    "native-math": general("main", "not args.no_native_math", "False"),
}
CONTROLS.update(PASS_CONTROLS)

# Retired edits above document the experiments in saved historical reports.
# Only live, isolated controls can be applied to the current compiler.
CONTROLS.update({
    "fast-fmul": general("runtime", "if compact_arithmetic or fast_arithmetic:", "if compact_arithmetic:"),
    "known-args": Control("main", "and args.known_args and not args.no_optimize",
                          "and False", "general", MODES,
                          "https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html#index-fipa-cp"),
    "invariant-load": Control("main", "args.no_invariant_load", "True", "general", ("speed",),
                              "https://llvm.org/docs/Passes.html#licm-loop-invariant-code-motion"),
    "string-length": Control("main", "args.no_string_length", "True"),
    "square-step": Control("main", "args.no_square_step", "True"),
    "call-eval": Control("main", "not args.no_call_eval", "False", "general", MODES),
    "literal-output": general("main", "args.no_literal_output", "True", "size"),
    "byte-extract": Control("main", "args.no_byte_extract", "True", "general", MODES),
    "scan-loops": Control("main", "args.no_scan_loops", "True"),
    "row-reuse": Control("main", "args.no_row_reuse", "True"),
    "array-sum": Control("main", "args.no_array_sum", "True"),
    "qsort-wr": Control("main", "args.no_qsort_wr", "True", modes=MODES),
    "dead-slot-loads": Control("main", "args.no_dead_slot_loads", "True", "general", MODES,
                               "https://llvm.org/doxygen/DeadMachineInstructionElim_8cpp_source.html"),
    "loop-ir-regs": Control("main", "args.no_loop_ir_regs", "True"),
    "local-values": Control("main", "args.no_local_values", "True", "general", MODES,
                            "https://www.cs.cornell.edu/courses/cs4120/2021sp/lectures/28cse/lec28-sp19.pdf"),
    "libc-regs": Control("main", "args.no_libc_regs", "True", "general", MODES,
                         "https://llvm.org/docs/LangRef.html#calling-conventions"),
    "stack-exchange": Control("main", "args.no_stack_exchange", "True", "general", MODES,
                              "https://www.cs.ru.ac.za/compilerbook/CSharpAndJava/book2005/book2005text/chap13.pdf#page=21"),
    "outline-merge": Control("main", "args.no_outline_merge", "True", "general", ("size",),
                             "https://llvm.org/docs/doxygen/MachineOutliner_8cpp_source.html"),
    "constant-reuse": Control("main", "args.no_constant_reuse", "True", "general", MODES,
                              "https://codebrowser.dev/gcc/gcc/postreload.cc.html#458"),
    "branch-fold": Control("main", "args.no_branch_fold", "True", "general", MODES,
                           "https://llvm.org/doxygen/BranchFolding_8cpp_source.html#l01559"),
    "pair-copy": Control("main", "args.no_pair_copy", "True", "general", MODES,
                         "https://llvm.org/doxygen/MachineCopyPropagation_8cpp_source.html#l00009"),
    "byte-forward": Control("main", "args.no_byte_forward", "True", "general", MODES,
                            "https://llvm.org/docs/doxygen/GVN_8cpp_source.html#l01685"),
})
SPEED_CONTROLS = ("outline-blocks", "compact-fmul", "fast-fadd", "fast-fdiv", "int-to-float", "fast-fmul",
                 "native-math", "small-printf", "call-eval", "known-args", "literal-output",
                 "byte-transfer", "scan-loops", "loop-ir", "row-reuse", "array-sum", "qsort-wr",
                 "string-length", "square-step", "invariant-load")
PREVIOUS_CONTROLS = (*SPEED_CONTROLS, "dead-slot-loads", "loop-ir-regs", "local-values", "libc-regs",
                 "stack-exchange", "outline-merge", "constant-reuse", "branch-fold", "pair-copy",
                 "byte-forward")


# The original audits used the size preset only for literal output.
# Keep their inventories separate from the current compiler.
RESTORED = {
    "speed-unroll": general("main", "args.no_speed_unroll", "True"),
    "byte-extract": Control("main", "args.byte_extract", "False", "general", MODES),
    "resident-loops": general("main", "args.resident_loops", "False"),
    "loop-eval": general("main", "args.loop_eval", "False"),
    "fast-pairs": general("main", "args.no_fast_pairs", "True"),
    "unroll-copy": Control("main", "args.no_unroll_copy", "True"),
    "rotate-speed": general("main", "args.no_rotate_speed", "True"),
    "avoid-rotation": general("main", "args.no_avoid_rotation", "True", "size"),
    "size-helpers": general("main", "optimize_code_size if args.size_helpers is None",
                            "False if args.size_helpers is None", "size"),
    "fast-div16": general("main", "args.no_fast_div16", "True"),
    "fast-unpack": general("main", "args.no_fast_unpack", "True"),
    "fast-fsub": general("main", "args.no_fast_fsub", "True"),
    "float-compare": Control("main", "args.no_float_compare", "True"),
    "compact-fcmp": general("main", "args.no_compact_fcmp", "True", "size"),
    "joint-ir": Control("main", "args.no_joint_ir", "True", "general", MODES),
    "partial-ir": Control("main", "args.no_partial_ir", "True", "general", MODES),
    "index": Control("main", "args.no_index", "True", "general", MODES),
}
# The two CRC controls apply only when the user requests tables.
CRC_CONTROLS = ("loop-ir", "loop-ir-regs")
LIVE_SPECS = {name: CONTROLS[name] for name in PREVIOUS_CONTROLS if name not in CRC_CONTROLS} | RESTORED
LIVE_CONTROLS = tuple(LIVE_SPECS)
LIVE_SPECS["literal-output"] = Control("main", "args.no_literal_output", "True", "general", MODES)


def add_trial_switch(edit, name):
    """Register an off switch in a private compiler without relying on help text."""
    line = "    _add_optimizer_test_options(parser)"
    edit("main", line, line + f'\n    parser.add_argument("--no-{name}", action="store_true", '
         'help=argparse.SUPPRESS)')


def trial_sources():
    """Use the pre-adoption source for patch-based experiments on retired passes."""
    revision = "7e1e021e8ffdc13489d9aeed0a46d566ca64a86d"
    archive = subprocess.check_output(
        ["git", "archive", revision, "src/uc80/*.py"], cwd=SOURCE.parents[1])
    with tarfile.open(fileobj=io.BytesIO(archive)) as files:
        for entry in files:
            if entry.isfile() and Path(entry.name).parent == Path("src/uc80"):
                yield Path(entry.name).name, files.extractfile(entry).read().decode()


def variant(root, control, *, historical=False):
    """Copy Python modules only. Both sides use the same library tree."""
    dest = root / "uc80"
    dest.mkdir()
    (dest / "lib").symlink_to(SOURCE / "lib", target_is_directory=True)
    sources = trial_sources() if historical else ((p.name, p.read_text()) for p in SOURCE.glob("*.py"))
    for name, text in sources:
        if control and name == control.module + ".py":
            text = control.edit(text)
        (dest / name).write_text(text)
    if control and not (dest / (control.module + ".py")).is_file():
        raise ValueError(f"missing control module {control.module}")


def programs():
    inventory = list(early.cases())
    refs = json.loads(early.GOLDEN.read_text())
    files = sources(early.ROOT, {case.path for case in inventory})
    for case in inventory:
        code = case.render(files)
        if early.digest(code) != refs[case.name]["sha256"]:
            raise ValueError(f"changed input {case.name}")
        yield case, code, refs[case.name]["output"]
    yield Case("modbus", "library", check_modbus.URL, check_modbus.DRIVER), check_modbus.source(), "ecfe\n"
    for name, code in check_loop_ir.applications():
        sha, expected = check_loop_ir.REFERENCES[name]
        if early.digest(code) != sha:
            raise ValueError(f"changed input {name}")
        yield Case("ir-" + name, "extract", name, ""), code, expected


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ""


def latest_compiler_change():
    """Reject stale local measurements after editing or rebuilding the compiler."""
    paths = [p for p in SOURCE.rglob("*")
             if p.suffix in {".py", ".h", ".mac", ".lib", ".rel"} and p.is_file()]
    shared = importlib.util.find_spec("uc_core")
    if shared and shared.origin:
        paths.extend(Path(shared.origin).parent.glob("*.py"))
    return max(p.stat().st_mtime_ns for p in paths)


def measure(job, *, stdin=""):
    row = early.measure(job, stdin=stdin)
    work = early.ROOT / "builds" / row["name"] / row["compiler"] / row["mode"]
    row.update(binary=checksum(work / "prog.com"), output=checksum(work / "output"))
    return row


@contextmanager
def isolated(control, *, historical=False):
    """Run child tools against the selected modules and restore the original path."""
    with tempfile.TemporaryDirectory() as temp:
        variant(Path(temp), control, historical=historical)
        previous = os.environ.get("PYTHONPATH")
        os.environ["PYTHONPATH"] = temp
        try:
            found = subprocess.check_output(["uc80", "--print-lib-dir"], text=True).strip()
            if Path(found).parent.resolve() != (Path(temp) / "uc80").resolve():
                raise RuntimeError(f"uc80 loaded the wrong package: {found}")
            yield
        finally:
            if previous is None:
                del os.environ["PYTHONPATH"]
            else:
                os.environ["PYTHONPATH"] = previous


def run(name, inputs, workers):
    control = None if name == "on" else LIVE_SPECS[name]
    modes = control.modes if control else MODES
    with isolated(control):
        compiler = early.LocalUc80()
        jobs = [(c, src, compiler, m, "policy-" + name, want)
                for m in modes for c, src, want in inputs]
        target = WORK / (name + ".csv")
        with target.with_suffix(".tmp").open("w", newline="") as f, ThreadPoolExecutor(workers) as pool:
            out = csv.DictWriter(f, FIELDS, lineterminator="\n")
            out.writeheader()
            for row in pool.map(measure, jobs):
                if row["status"] != "PASS" and not early.known_mismatch(row, early.ROOT):
                    print(name, row["name"], row["mode"], row["status"], flush=True)
                out.writerow(row)
                f.flush()
        target.with_suffix(".tmp").replace(target)
        print(name, len(jobs), "builds", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-j", type=int, default=6)
    parser.add_argument("controls", nargs="*", help="default: on and every off control")
    args = parser.parse_args()
    names = ["on", *LIVE_CONTROLS]
    if set(args.controls) - set(names):
        parser.error("unknown or retired control")
    if not early.ticks_path().is_file() or os.environ.get("UC80_BENCH_FLAGS"):
        parser.error("check ticks path and unset UC80_BENCH_FLAGS")
    WORK.mkdir(parents=True, exist_ok=True)
    inputs = list(programs())
    for name in args.controls or names:
        run(name, inputs, args.j)


if __name__ == "__main__":
    main()
