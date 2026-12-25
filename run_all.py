"""Runs the full pipeline: data -> analysis -> Excel -> Power BI export -> SQL demo."""
import subprocess, sys
for s in ["python/01_generate_data.py", "python/02_ab_test_analysis.py",
          "python/03_build_excel.py", "python/04_export_powerbi.py", "sql/run_sql_demo.py"]:
    print(f"\n>>> {s}"); subprocess.run([sys.executable, s], check=True)
