"""系统路径配置。"""
import os
from pathlib import Path
PROJECT_ROOT=Path(__file__).resolve().parent.parent

def get_database_path()->Path:
    configured=os.getenv("SALARY_DB_PATH")
    return Path(configured).expanduser().resolve() if configured else PROJECT_ROOT/"data"/"database"/"salary.db"
