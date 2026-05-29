"""
Master Pipeline: Run experiments → Analyze → Generate tables → Compile LaTeX.
Runs autonomously overnight. All output logged to pipeline.log
"""
import subprocess
import sys
import os
import time
import datetime
from pathlib import Path

BASE = Path(__file__).parent.parent
CODE = BASE / 'code'
RESULTS = BASE / 'results'
LATEX = BASE / 'latex'
LOG_FILE = BASE / 'pipeline.log'


def log(msg):
    ts = datetime.datetime.now().strftime('%H:%M:%S')
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(line + '\n')


def run_step(name, cmd_parts, cwd=None):
    """Run a pipeline step. Returns True on success."""
    log(f"=== STEP: {name} ===")
    log(f"Command: {' '.join(cmd_parts)}")

    try:
        result = subprocess.run(
            cmd_parts,
            cwd=str(cwd) if cwd else str(CODE),
            capture_output=True,
            text=True,
            timeout=7200,  # 2 hour max per step
        )
        if result.stdout:
            for line in result.stdout.strip().split('\n')[-30:]:
                log(f"  out: {line}")
        if result.returncode != 0:
            log(f"FAILED (exit={result.returncode})")
            if result.stderr:
                log(f"STDERR: {result.stderr[:1000]}")
            return False
        log(f"COMPLETED: {name}")
        return True
    except subprocess.TimeoutExpired:
        log(f"TIMEOUT: {name} exceeded 2 hours")
        return False
    except Exception as e:
        log(f"ERROR: {name} - {e}")
        return False


def main():
    log("="*70)
    log("SG-RRT* AUTONOMOUS PIPELINE STARTED")
    log(f"Base directory: {BASE}")
    log("="*70)

    # Create directories
    os.makedirs(RESULTS, exist_ok=True)
    os.makedirs(LATEX, exist_ok=True)
    os.makedirs(RESULTS / 'figures', exist_ok=True)

    # ===================================================================
    # STEP 1: Full Experiment
    # ===================================================================
    log(f"\nSTEP 1/5: Running full experiment (5 maps x 5 algs x 5 pairs x 3 seeds = 375 runs)")
    log("Estimated time: 40-60 minutes")

    if not run_step("Full Experiment",
                    [sys.executable, '-u', str(CODE / 'full_experiment.py')],
                    cwd=CODE):
        log("Experiment failed. Check logs. Aborting.")
        return

    # Verify results file exists
    results_json = RESULTS / 'full_experiment_results.json'
    if not results_json.exists():
        log(f"ERROR: Results file not found: {results_json}")
        return
    log(f"Results saved: {results_json} ({os.path.getsize(results_json)} bytes)")

    # ===================================================================
    # STEP 2: Analyze Results → LaTeX Tables
    # ===================================================================
    log(f"\nSTEP 2/5: Analyzing results and generating LaTeX tables")

    if not run_step("Analyze Results",
                    [sys.executable, '-u', str(CODE / 'analyze_results.py'),
                     '--results', str(results_json)],
                    cwd=CODE):
        log("Analysis failed.")
        return

    # ===================================================================
    # STEP 3: Generate Figures
    # ===================================================================
    log(f"\nSTEP 3/5: Generating publication figures")

    if not run_step("Generate Figures",
                    [sys.executable, '-u', str(CODE / 'visualize.py')],
                    cwd=CODE):
        log("Figure generation failed (non-critical, continuing).")

    # ===================================================================
    # STEP 4: Compile LaTeX → PDF
    # ===================================================================
    log(f"\nSTEP 4/5: Compiling LaTeX to PDF")

    tex_file = LATEX / 'paper.tex'
    if not tex_file.exists():
        log(f"ERROR: LaTeX file not found: {tex_file}")
        log("Make sure the paper content has been inserted into latex/paper.tex")
        return

    # Try pdflatex first, then tectonic as fallback
    for compiler in ['pdflatex', 'tectonic']:
        try:
            result = subprocess.run(
                [compiler, '-version'],
                capture_output=True, text=True, timeout=10
            )
            if result.returncode == 0:
                log(f"Using LaTeX compiler: {compiler}")
                latex_result = subprocess.run(
                    [compiler, str(tex_file)],
                    cwd=str(LATEX), capture_output=True, text=True, timeout=600
                )
                if latex_result.returncode == 0:
                    log(f"PDF compiled successfully: {LATEX}/paper.pdf")
                else:
                    log(f"LaTeX compilation warnings (may be OK): {latex_result.stderr[:500]}")
                break
        except Exception:
            continue
    else:
        log("No LaTeX compiler found (pdflatex/tectonic). Skipping PDF compilation.")
        log("Install MiKTeX or tectonic for PDF output.")

    # ===================================================================
    # STEP 5: Generate Pipeline Report
    # ===================================================================
    log(f"\nSTEP 5/5: Generating pipeline completion report")

    report = []
    report.append("="*60)
    report.append("SG-RRT* EXPERIMENT PIPELINE — COMPLETION REPORT")
    report.append(f"Completed: {datetime.datetime.now()}")
    report.append("="*60)
    report.append("")
    report.append("Output files:")
    for f in sorted(BASE.rglob('*')):
        if f.is_file() and any(ext in f.suffix for ext in ['.pdf', '.tex', '.json', '.png', '.md']):
            size = os.path.getsize(f)
            report.append(f"  {f.relative_to(BASE)} ({size:,} bytes)")

    report.append("")
    report.append("Next steps:")
    report.append("  1. Review paper content in latex/paper.tex")
    report.append("  2. Check tables in latex/table*.tex")
    report.append("  3. Review figures in results/figures/")
    report.append("  4. Run: cd latex && pdflatex paper.tex && bibtex paper && pdflatex paper.tex && pdflatex paper.tex")
    report.append("  5. Submit to target journal")

    report_text = '\n'.join(report)
    log(report_text)

    with open(BASE / 'PIPELINE_REPORT.txt', 'w', encoding='utf-8') as f:
        f.write(report_text)

    log("\n" + "="*70)
    log("PIPELINE COMPLETE")
    log(f"Full log: {LOG_FILE}")
    log("="*70)


if __name__ == '__main__':
    # Redirect all output to log file as well
    main()
