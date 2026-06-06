#!/usr/bin/env python3
import sys
import subprocess
from pathlib import Path

def run_script(script_name):
    """Run a Python script and return success status"""
    print(f"\n{'='*60}")
    print(f"Running {script_name}...")
    print(f"{'='*60}\n")
    
    try:
        result = subprocess.run(
            [sys.executable, str(script_name)],
            check=True
        )
        return True
    except subprocess.CalledProcessError as e:
        print(f"\nERROR: {script_name} failed with exit code {e.returncode}")
        return False
    except FileNotFoundError:
        print(f"\nERROR: {script_name} not found")
        return False

def main():
    scripts = [
        "1_LookupPrc.py",
        "2_InsertPrc.py"
    ]
    
    print("\n" + "="*60)
    print("PRICE UPDATE WORKFLOW")
    print("="*60)
    print("\nDependencies:")
    #print("  ✓ geckodriver.exe in working directory")
    print("  ✓ stock_prices.ods with 'Prices' sheet")
    print("  ✓ Finnhub API key configured in 1_LookupPrc.py")
    #print("  ✓ Python packages: selenium, requests, odfpy")
    print("  ✓ Python packages: yfinance, requests, odfpy")
    print("\nFor full details, see DEPENDENCIES.txt")
    print("="*60 + "\n")
    
    for script in scripts:
        if not run_script(script):
            print("\nWorkflow stopped due to error.")
            sys.exit(1)
    
    print(f"\n{'='*60}")
    print("✓ All scripts completed successfully!")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    main()
