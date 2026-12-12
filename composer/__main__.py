"""``python3 -m composer`` — equivalent to ``bin/composer``."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
