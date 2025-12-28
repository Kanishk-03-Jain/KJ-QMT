import os
import importlib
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

    exts = ('.js', '.jsx', '.ts')

    total_ops_count, total_opnds_count, variables = _gather_file_data(project_dir, ignore_dirs, exts)

    print("Running Complexity Analysis (JavaScript)...")
    execute_complexity_analysis(project_dir, ignore_dirs, complexity_csv, file_extensions=exts)

    print("Running Dependency Analysis (JavaScript)...")
    execute_dependency_analysis(project_dir, ignore_dirs, dependency_csv, file_extensions=exts)

    print("Running Scope Analysis (JavaScript)...")
    execute_scope_analysis(project_dir, ignore_dirs, scope_csv, file_extensions=exts, variables_map=variables)

    print("Running Defect Analysis (JavaScript)...")
    execute_defect_analysis(project_dir, ignore_dirs, defect_csv, file_extensions=exts)

    print("Running OOP Analysis (JavaScript)...")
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

