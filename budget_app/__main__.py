"""python -m budget_app 으로 실행할 때의 시작점."""

import sys

from .cli.main import main

sys.exit(main())
