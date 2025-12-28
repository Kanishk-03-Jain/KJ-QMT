import os
import importlib
import re
import sys
from collections import Counter

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
COMPUTATION_PATH = os.path.abspath(os.path.join(CURRENT_DIR, "../../computation"))
sys.path.insert(0, COMPUTATION_PATH)

_complexity = importlib.import_module("complexity_calculator")
_dependency = importlib.import_module("dependency_analyzer")
_scope = importlib.import_module("scope_tracker")
_defect = importlib.import_module("defect_predictor")
_oop = importlib.import_module("oop_analyzer")

execute_complexity_analysis = _complexity.execute_complexity_analysis
execute_dependency_analysis = _dependency.execute_dependency_analysis
execute_scope_analysis = _scope.execute_scope_analysis
execute_defect_analysis = _defect.execute_defect_analysis
execute_oop_analysis = _oop.execute_oop_analysis


def _extract_cpp_variables(filepath):
    """Heuristic extractor for C/C++ that collects variable names visible up to each line.
    Detects simple declarations and assignments. Not a full parser."""
    var_set = set()
    result = {}

    type_re = re.compile(r"\b(?:int|float|double|char|bool|auto|long|short|unsigned|size_t|std::string|string)\b\s+([A-Za-z_]\w*)")
    func_def_re = re.compile(r"^[A-Za-z_\*\s:&<>]+\s+([A-Za-z_]\w*)\s*\((.*?)\)\s*(?:\{|;)")

    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()

    for i, line in enumerate(lines, start=1):
        mfunc = func_def_re.match(line.strip())
        if mfunc:
            params = mfunc.group(2)
            for p in [pp.strip() for pp in params.split(',') if pp.strip()]:
                parts = p.split()
                name = parts[-1].replace('*', '').replace('&', '').strip()
                name = name.split('=')[0]
                if name and name.isidentifier():
                    var_set.add(name)

        for m in type_re.findall(line):
            name = m
            if name and name.isidentifier():
                var_set.add(name)

        am = re.findall(r"([A-Za-z_]\w*)\s*=", line)
        for name in am:
            if name and name.isidentifier():
                var_set.add(name)

        result[i] = sorted(var_set)

    return result


def _gather_file_data(project_dir, ignore_dirs, exts):
    total_ops = []
    total_opnds = []
    variables = {}

    for root, dirs, files in os.walk(project_dir):
        dirs[:] = [d for d in dirs if d not in ignore_dirs]
        for f in files:
            if f.endswith(exts):
                path = os.path.join(root, f)
                try:
                    ops, opnds, _ = _complexity.extract_tokens(path)
                except Exception:
                    ops, opnds = [], []
                total_ops.extend(ops)
                total_opnds.extend(opnds)

                try:
                    var_map = _extract_cpp_variables(path)
                except Exception:
                    try:
                        var_map = _scope.analyze_file(path)
                    except Exception:
                        var_map = {}
                variables[path] = var_map

    return dict(Counter(total_ops)), dict(Counter(total_opnds)), variables


def process_language(project_dir, ignore_dirs, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    complexity_csv = os.path.join(output_dir, "halstead_report.csv")
    dependency_csv = os.path.join(output_dir, "information_flow_metrics.csv")
    scope_csv = os.path.join(output_dir, "live_variable_metrics.csv")
    defect_csv = os.path.join(output_dir, "defect_matrix.csv")
    oop_csv = os.path.join(output_dir, "oop_metrics.csv")

    exts = ('.c', '.cpp', '.cc', '.h', '.hpp')

    total_ops_count, total_opnds_count, variables = _gather_file_data(project_dir, ignore_dirs, exts)

    print("Running Complexity Analysis (C/C++)...")
    execute_complexity_analysis(project_dir, ignore_dirs, complexity_csv, file_extensions=exts)

    print("Running Dependency Analysis (C/C++)...")
    execute_dependency_analysis(project_dir, ignore_dirs, dependency_csv, file_extensions=exts)

    print("Running Scope Analysis (C/C++)...")
    execute_scope_analysis(project_dir, ignore_dirs, scope_csv, file_extensions=exts, variables_map=variables)

    print("Running Defect Analysis (C/C++)...")
    execute_defect_analysis(project_dir, ignore_dirs, defect_csv, file_extensions=exts)

    print("Running OOP Analysis (C/C++)...")
    execute_oop_analysis(project_dir, ignore_dirs, oop_csv, file_extensions=exts)

    return {
        'halstead': complexity_csv,
        'information_flow': dependency_csv,
        'live_variables': scope_csv,
        'defect_matrix': defect_csv,
        'oop_metrics': oop_csv,
        'total_ops': total_ops_count,
        'total_opnds': total_opnds_count,
        'variables': variables
    }

