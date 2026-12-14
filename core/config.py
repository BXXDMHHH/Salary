import os
from pathlib import Path
PROJECT_ROOT=Path(__file__).resolve().parent.parent
def get_database_path()->Path:
    value=os.getenv("SALARY_DB_PATH")
    return Path(value).expanduser().resolve() if value else PROJECT_ROOT/"data/database/salary.db"
