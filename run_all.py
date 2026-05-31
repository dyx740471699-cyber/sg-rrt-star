"""
SG-RRT* Paper — Complete Pipeline
==================================
One command to run everything:
    python run_all.py

Steps:
  1. Validate environment & maps
  2. Run full experiment (300 runs, ~60 min)
  3. Analyze results -> LaTeX tables
  4. Generate all figures
  5. Build final Word document

Usage:
    python run_all.py              # Full pipeline
    python run_all.py --quick      # Quick test (1 map, 1 pair, 1 seed)
    python run_all.py --skip-exp   # Skip experiment, use existing data
    python run_all.py --doc-only   # Only rebuild Word document
"""
import sys
import os
import time
import subprocess
from pathlib import Path

BASE = Path(__file__).parent
CODE = BASE / 'code'
RESULTS = BASE / 'results'
LATEX = BASE / 'latex'

os.makedirs(RESULTS, exist_ok=True)
os.makedirs(RESULTS / 'figures', exist_ok=True)
os.makedirs(LATEX, exist_ok=True)


def step(name, cmd, cwd=CODE):
    """Run a pipeline step. Exits on failure."""
    print(f"\n{'='*60}")
    print(f"  {name}")
    print(f"{'='*60}")
    print(f"  Command: {' '.join(cmd)}")
    t0 = time.time()
    result = subprocess.run(cmd, cwd=str(cwd))
    elapsed = time.time() - t0
    if result.returncode != 0:
        print(f"  FAILED (exit={result.returncode}, {elapsed:.0f}s)")
        sys.exit(1)
    print(f"  OK ({elapsed:.0f}s)")


def main():
    quick = '--quick' in sys.argv
    skip_exp = '--skip-exp' in sys.argv
    doc_only = '--doc-only' in sys.argv

    print("="*60)
    print("  SG-RRT* Paper Pipeline")
    print("="*60)
    print(f"  Base: {BASE}")
    print(f"  Mode: {'QUICK' if quick else 'FULL'}")
    print()

    # Step 0: Validate environment
    py = sys.executable
    step("Step 0: Validate environment",
         [py, '-c', 'import numpy, scipy, matplotlib; print("  All imports OK")'],
         cwd=BASE)

    if doc_only:
        step("Build Word document",
             [py, '-u', str(CODE / 'paper_final_build.py')])
        print(f"\n  Done: {BASE / 'paper_final.docx'}")
        return

    # Step 1: Experiment (optional)
    if not skip_exp:
        exp_script = str(CODE / 'full_experiment.py')
        step(f"Step 1: Run experiment ({'quick' if quick else 'full'})",
             [py, '-u', exp_script] + (['--quick'] if quick else []))

    # Step 2: Analyze
    results_json = RESULTS / 'full_experiment_results.json'
    if not results_json.exists():
        print(f"  WARNING: {results_json} not found, skipping analysis")
    else:
        step("Step 2: Analyze results",
             [py, '-u', str(CODE / 'analyze_results.py'),
              '--results', str(results_json)])

    # Step 3: Generate figures
    step("Step 3: Generate figures",
         [py, '-u', str(CODE / 'visualize.py')])

    # Step 4: Convergence curves + stats
    step("Step 4: Convergence + statistics",
         [py, '-u', str(CODE / 'gen_convergence.py')])

    # Step 5: Build English Word document
    step("Step 5: Build English Word document",
         [py, '-u', str(CODE / 'paper_final_build.py')])

    # Step 6: Build Chinese Word document
    if (CODE / 'build_chinese_paper.py').exists():
        step("Step 6: Build Chinese Word document",
             [py, '-u', str(CODE / 'build_chinese_paper.py')])

    # Done
    docx = BASE / 'paper_final.docx'
    size_mb = os.path.getsize(docx) / (1024*1024) if docx.exists() else 0
    cn_docx = BASE / '论文_中文版_给导师.docx'
    print(f"\n{'='*60}")
    print(f"  PIPELINE COMPLETE")
    print(f"{'='*60}")
    print(f"  English Word:  {docx} ({size_mb:.1f} MB)")
    if cn_docx.exists():
        print(f"  Chinese Word:  {cn_docx}")
    print(f"  Results data:  {results_json}")
    print(f"  Figures:       {RESULTS / 'figures'}")
    print(f"  LaTeX tables:  {LATEX}")
    print(f"\n  Next: Open paper_final.docx, review, Save as PDF, submit.")


if __name__ == '__main__':
    main()
