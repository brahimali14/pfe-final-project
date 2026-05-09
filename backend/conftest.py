"""
Root conftest for the backend package.
Adds the backend directory to sys.path so that `import app.*` works
regardless of which directory pytest is invoked from.
"""
import sys
from pathlib import Path

# Insert the backend root (this file's directory) at the front of sys.path.
sys.path.insert(0, str(Path(__file__).parent))
