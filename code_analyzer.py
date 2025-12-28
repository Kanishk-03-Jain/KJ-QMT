import os
import sys
import csv
from collections import Counter

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ANALYZERS_PATH = os.path.join(CURRENT_DIR, "analyzers", "computation")
sys.path.append(ANALYZERS_PATH)

from importlib import import_module

language_identifier = import_module("analyzers.language_processors.language_identifier")


def get_user_input():
    project_dir = input("Enter project directory path to analyze: ").strip()
    while not os.path.exists(project_dir):
        print("Directory not found. Try again.")
        project_dir = input("Enter project directory path to analyze: ").strip()

    ignore_input = input("Enter comma-separated folder/file names to ignore: ").strip()
    ignore_dirs = set(map(str.strip, ignore_input.split(","))) if ignore_input else set()

    output_dir = input("Enter directory path to save CSV reports: ").strip()
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Created directory: {output_dir}")

    complexity_csv = os.path.join(output_dir, "halstead_report.csv")
    dependency_csv = os.path.join(output_dir, "information_flow_metrics.csv")
    scope_csv = os.path.join(output_dir, "live_variables_report.csv")

    return project_dir, ignore_dirs, complexity_csv, dependency_csv, scope_csv


def execute_code_analysis(project_dir=None, ignore_dirs=None, output_dir=None):
    if not project_dir:
        project_dir = input("Enter project directory: ").strip()
        if not project_dir:
            raise ValueError("Project directory cannot be empty")
    
    if not os.path.exists(project_dir):
        raise ValueError(f"Project directory does not exist: {project_dir}")
    if not os.path.isdir(project_dir):
        raise ValueError(f"Project path is not a directory: {project_dir}")
    
    if not ignore_dirs:
        ignore_input = input("Enter comma-separated folders to ignore: ").strip()
        ignore_dirs = set(map(str.strip, ignore_input.split(","))) if ignore_input else set()
    
    if not output_dir:
        output_dir = input("Enter output directory for CSVs: ").strip()
        if not output_dir:
            raise ValueError("Output directory cannot be empty")

    os.makedirs(output_dir, exist_ok=True)

    langs = language_identifier.identify_languages(project_dir)
    print(f"Detected languages: {langs}")

    if not langs:
        print("No recognizable source files found. Please provide a valid project directory.")
        return {}

    all_results = {}
    for lang in langs:
        try:
            processor_mod = import_module(f"analyzers.language_processors.{lang}.language_processor")
        except Exception as e:
            print(f"Processor for language '{lang}' not found or failed to load: {e}")
            all_results[lang] = {"error": str(e)}
            continue

        lang_output = os.path.join(output_dir, lang)
        os.makedirs(lang_output, exist_ok=True)

        print(f"Running metrics using processor for: {lang}")
        try:
            print(f"  About to call processor_mod.process_language for {lang}")
            results = processor_mod.process_language(project_dir, ignore_dirs, lang_output)
            print(f"  Finished processor_mod.process_language for {lang}")
            all_results[lang] = results
        except Exception as e:
            print(f"Error running processor for {lang}: {e}")
            all_results[lang] = {"error": str(e)}

    print("\nAll analyses complete!")
    combined = {
        "total_ops": {},
        "total_opnds": {},
        "variables": {},
        "halstead_csv": os.path.join(output_dir, "combined_halstead.csv"),
        "information_flow_csv": os.path.join(output_dir, "combined_information_flow.csv"),
        "live_variables_csv": os.path.join(output_dir, "combined_live_variables.csv"),
        "defect_matrix_csv": os.path.join(output_dir, "combined_defect_matrix.csv"),
        "oop_metrics_csv": os.path.join(output_dir, "combined_oop_metrics.csv"),
    }

    ops_counter = Counter()
    opnds_counter = Counter()

    complexity_files = []
    dependency_files = []
    scope_files = []
    defect_files = []
    oop_files = []

    for lang, res in all_results.items():
        if not isinstance(res, dict):
            continue
        if res.get("total_ops"):
            ops_counter.update(res.get("total_ops", {}))
        if res.get("total_opnds"):
            opnds_counter.update(res.get("total_opnds", {}))
        if res.get("variables"):
            combined_vars = res.get("variables")
            for p, vm in combined_vars.items():
                combined["variables"][p] = vm

        if res.get("halstead"):
            complexity_files.append(res.get("halstead"))
        if res.get("information_flow"):
            dependency_files.append(res.get("information_flow"))
        if res.get("live_variables"):
            scope_files.append(res.get("live_variables"))
        if res.get("defect_matrix"):
            defect_files.append(res.get("defect_matrix"))
        if res.get("oop_metrics"):
            oop_files.append(res.get("oop_metrics"))

    combined["total_ops"] = dict(ops_counter)
    combined["total_opnds"] = dict(opnds_counter)

    def _merge_csvs(sources, dest_path):
        if not sources:
            return None
        first = True
        with open(dest_path, "w", newline="", encoding="utf-8") as out_f:
            writer = None
            for src in sources:
                try:
                    with open(src, "r", encoding="utf-8", errors="ignore") as in_f:
                        reader = csv.reader(in_f)
                        rows = list(reader)
                        if not rows:
                            continue
                        header, data_rows = rows[0], rows[1:]
                        if first:
                            writer = csv.writer(out_f)
                            writer.writerow(header)
                            first = False
                        for r in data_rows:
                            writer.writerow(r)
                except FileNotFoundError:
                    continue
        return dest_path

    _merge_csvs(complexity_files, combined["halstead_csv"]) if complexity_files else None
    _merge_csvs(dependency_files, combined["information_flow_csv"]) if dependency_files else None
    _merge_csvs(scope_files, combined["live_variables_csv"]) if scope_files else None
    _merge_csvs(defect_files, combined["defect_matrix_csv"]) if defect_files else None
    _merge_csvs(oop_files, combined["oop_metrics_csv"]) if oop_files else None

    all_results["combined"] = combined
    return all_results


if __name__ == "__main__":
    execute_code_analysis()

