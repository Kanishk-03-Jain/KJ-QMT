import os
import re
import csv
from collections import defaultdict

FUNCTION_DEF_REGEX = re.compile(r'function\s+([A-Za-z0-9_]+)|([A-Za-z0-9_]+)\s*=\s*\(.*?\)\s*=>')
FUNCTION_CALL_REGEX = re.compile(r'([A-Za-z0-9_]+)\s*\(')


def extract_functions_and_calls(filepath):
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        code = f.read()
    
    functions = set()
    for match in FUNCTION_DEF_REGEX.findall(code):
        func_name = match[0] if match[0] else match[1]
        if func_name:
            functions.add(func_name)
    
    calls = [m for m in FUNCTION_CALL_REGEX.findall(code)
             if m not in ['if', 'for', 'while', 'switch', 'return']]
    
    return functions, calls, len(code.splitlines())


def execute_dependency_analysis(project_dir, ignore_dirs , output_csv, file_extensions=('.js', '.jsx')):
    if not project_dir or not project_dir.strip():
        raise ValueError("Project directory cannot be empty")
    if not output_csv or not output_csv.strip():
        raise ValueError("Output CSV path cannot be empty")
    
    all_funcs = defaultdict(set)
    all_calls = defaultdict(list)
    all_lengths = {}

    for root, dirs, files in os.walk(project_dir):
        dirs[:] = [d for d in dirs if d not in ignore_dirs]
        
        for file in files:
            if file.endswith(file_extensions):
                path = os.path.join(root, file)
                print(f"Analyzing: {path}")
                funcs, calls, length = extract_functions_and_calls(path)
                all_funcs[path] = funcs
                all_calls[path] = calls
                all_lengths[path] = length

    fan_in = defaultdict(int)
    fan_out = defaultdict(int)
    func_to_file = {}

    for file, funcs in all_funcs.items():
        for func in funcs:
            func_to_file[func] = file

    for file, calls in all_calls.items():
        unique_calls = set(calls)
        fan_out[file] = len(unique_calls)
        for call in unique_calls:
            if call in func_to_file:
                fan_in[func_to_file[call]] += 1

    results = []
    for file in all_funcs.keys():
        L = all_lengths[file]
        FI = fan_in[file] if fan_in[file] > 0 else 1
        FO = fan_out[file] if fan_out[file] > 0 else 1
        complexity = (FI * FO) ** 2
        results.append((file, L, FI, FO, complexity))

    with open(output_csv, mode="w", newline='', encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["File", "Length", "FanIn", "FanOut", "Complexity"])
        for file, L, FI, FO, C in sorted(results, key=lambda x: x[-1], reverse=True):
            writer.writerow([file, L, FI, FO, C])

    print(f"\n Dependency Analysis Metrics saved to: {output_csv}")

