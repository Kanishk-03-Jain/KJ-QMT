import os
import sys
import streamlit as st

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from code_analyzer import get_user_input, execute_code_analysis


st.set_page_config(page_title="KJ-QMT", layout="wide")

st.title("KJ-QMT - Software Quality Metrics Analyzer")

project_dir = st.text_input("Enter Project Directory Path", "")
ignore_input = st.text_input("Comma-separated Folders to Ignore", "node_modules,dist,build,.next")
output_dir = st.text_input("Output Directory for Reports", "reports")

if st.button("Run Analysis"):
    if not os.path.exists(project_dir):
        st.error("Invalid project directory path!")
    else:
        ignore_dirs = set(map(str.strip, ignore_input.split(",")))
        os.makedirs(output_dir, exist_ok=True)

        complexity_csv = os.path.join(output_dir, "halstead_report.csv")
        dependency_csv = os.path.join(output_dir, "information_flow_metrics.csv")
        scope_csv = os.path.join(output_dir, "live_variable_metrics.csv")

        st.info("Running all analyses... please wait")

        try:
            with st.spinner("Running Code Analysis..."):
                from analyzers.computation.complexity_calculator import execute_complexity_analysis
                from analyzers.computation.dependency_analyzer import execute_dependency_analysis
                from analyzers.computation.scope_tracker import execute_scope_analysis

                execute_complexity_analysis(project_dir, ignore_dirs, complexity_csv)
                execute_dependency_analysis(project_dir, ignore_dirs, dependency_csv)
                execute_scope_analysis(project_dir, ignore_dirs, scope_csv)

            st.success("All analyses complete!")

            if os.path.exists(complexity_csv):
                st.download_button("Download Complexity Report", open(complexity_csv, "rb"), file_name="halstead_report.csv")
            if os.path.exists(dependency_csv):
                st.download_button("Download Dependency Report", open(dependency_csv, "rb"), file_name="information_flow_metrics.csv")
            if os.path.exists(scope_csv):
                st.download_button("Download Scope Report", open(scope_csv, "rb"), file_name="live_variable_metrics.csv")

        except Exception as e:
            st.error(f"Error during analysis: {e}")

