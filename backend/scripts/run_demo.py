"""Run complete demo pipeline."""

import sys
import time
from pathlib import Path

print("""
╔═══════════════════════════════════════════════════════════╗
║  Actuelia Afrique - Auto Pricing Suite                   ║
║  Demo Pipeline                                            ║
╚═══════════════════════════════════════════════════════════╝
""")

print("This demo would run the complete pipeline:")
print("  1. Upload datasets (primes + sinistres)")
print("  2. Map fields to target schema")
print("  3. Join datasets")
print("  4. Train GLM models")
print("  5. Build tariff table")
print("  6. Run backtest")
print("  7. Generate reports")
print()
print("To run the demo:")
print("  1. Start the application: make up")
print("  2. Open frontend: http://localhost:5173")
print("  3. Use the UI to upload synthetic data from /data/synthetic/")
print("  4. Follow the workflow: Ingest → Map → Join → Model → Price → Backtest")
print()
print("API Documentation available at: http://localhost:8000/docs")
