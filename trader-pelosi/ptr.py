#!/usr/bin/env python3
"""Indian public-disclosure importer. Historical filename retained for compatibility."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from indian_disclosures import main
if __name__ == "__main__":
    sys.exit(main("disclosures"))
