import os
import importlib
from collections import Counter
import re
import sys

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
                    var_map = _extract_python_variables(path)
                    print(f"  Extracted {len(var_map)} lines of variables from {path}")
                except Exception as e:
                    print(f"  Error extracting Python variables from {path}: {e}")
                    try:
                        var_map = _scope.analyze_file(path)
                    except Exception:
                        var_map = {}
                variables[path] = var_map
    return dict(Counter(total_ops)), dict(Counter(total_opnds)), variables


def _extract_python_variables(filepath):
    """Heuristic-based extractor that returns a mapping of
    line number -> list of variables visible up to that line. It detects
    assignments, function parameters, for-loop variables, etc."""
    var_set = set()
    func_def_re = re.compile(r"\bdef\s+[A-Za-z_]\w*\s*\((.*?)\)\s*:")
    assign_re = re.compile(r"\b([A-Za-z_]\w*)\s*=(?!=)")
    for_re = re.compile(r"\bfor\s+([A-Za-z_][\w,\s]*)\s+in\s+")
    class_re = re.compile(r"\bclass\s+[A-Za-z_]\w*")
    with_re = re.compile(r"\bwith\s+.*\s+as\s+([A-Za-z_]\w*)")

    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()

    result = {}
    for i, line in enumerate(lines, start=1):
        m = func_def_re.search(line)
        if m:
            params = m.group(1)
            for p in [p.strip() for p in params.split(',') if p.strip()]:
                name = p.split('=')[0].split(':')[0].strip()
                name = name.lstrip('*').strip()
                if name and name.isidentifier():
                    var_set.add(name)

        mfor = for_re.search(line)
        if mfor:
            vars_part = mfor.group(1)
            for v in [vv.strip() for vv in vars_part.split(',')]:
                if v and v.isidentifier():
                    var_set.add(v)

        mwith = with_re.search(line)
        if mwith:
            name = mwith.group(1)
            if name and name.isidentifier():
                var_set.add(name)

        for name in assign_re.findall(line):
            if name and name.isidentifier() and name not in ('if', 'elif', 'while', 'for', 'def', 'class', 'return'):
                var_set.add(name)

        result[i] = sorted(var_set)
    print(f"  Extracted {len(result)} lines of variables from {filepath}")
    return result


def process_language(project_dir, ignore_dirs, output_dir):
    print(f"🚀 PYTHON PROCESSOR process_language called with project_dir={project_dir}")
    os.makedirs(output_dir, exist_ok=True)
    complexity_csv = os.path.join(output_dir, "halstead_report.csv")
    dependency_csv = os.path.join(output_dir, "information_flow_metrics.csv")
    scope_csv = os.path.join(output_dir, "live_variable_metrics.csv")
    defect_csv = os.path.join(output_dir, "defect_matrix.csv")
    oop_csv = os.path.join(output_dir, "oop_metrics.csv")

    exts = ('.py',)
    print(f"🚀 Calling _gather_file_data...")
    total_ops_count, total_opnds_count, variables = _gather_file_data(project_dir, ignore_dirs, exts)
    print(f"🚀 _gather_file_data complete. Variables dict has {len(variables)} files")

    print("Running Complexity Analysis (Python)...")
    execute_complexity_analysis(project_dir, ignore_dirs, complexity_csv, file_extensions=exts)

    print("Running Dependency Analysis (Python)...")
    execute_dependency_analysis(project_dir, ignore_dirs, dependency_csv, file_extensions=exts)

    print("Running Scope Analysis (Python)...")
    execute_scope_analysis(project_dir, ignore_dirs, scope_csv, file_extensions=exts, variables_map=variables)

    print("Running Defect Analysis (Python)...")
    execute_defect_analysis(project_dir, ignore_dirs, defect_csv, file_extensions=exts)

    print("Running OOP Analysis (Python)...")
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

