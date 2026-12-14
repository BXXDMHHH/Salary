"""SQLite schema 与事务管理。"""
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

SCHEMA="""
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS employees(employee_id TEXT PRIMARY KEY,employee_name TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'active',created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS employee_mapping(id INTEGER PRIMARY KEY AUTOINCREMENT,source_company TEXT NOT NULL,source_name TEXT NOT NULL,employee_id TEXT NOT NULL REFERENCES employees(employee_id),confirmed_by TEXT,confirmed_at TEXT,UNIQUE(source_company,source_name));
CREATE TABLE IF NOT EXISTS import_batches(batch_id INTEGER PRIMARY KEY AUTOINCREMENT,payroll_month TEXT NOT NULL,module_type TEXT NOT NULL,source_file TEXT NOT NULL,source_file_hash TEXT,imported_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,status TEXT NOT NULL DEFAULT 'preview',note TEXT);
CREATE INDEX IF NOT EXISTS idx_batches_month_module ON import_batches(payroll_month,module_type);
CREATE TABLE IF NOT EXISTS social_security_records(id INTEGER PRIMARY KEY AUTOINCREMENT,batch_id INTEGER NOT NULL REFERENCES import_batches(batch_id),payroll_month TEXT NOT NULL,source_company TEXT NOT NULL,employee_name TEXT NOT NULL,employee_id TEXT REFERENCES employees(employee_id),group_name TEXT,project_name TEXT,social_base TEXT,employer_pension TEXT,employer_medical TEXT,employer_unemployment TEXT,employer_injury TEXT,employer_maternity TEXT,employer_total TEXT,employee_pension TEXT,employee_medical_major TEXT,employee_unemployment TEXT,employee_difference TEXT,employee_total TEXT,remark TEXT,source_sheet TEXT,source_row INTEGER,UNIQUE(batch_id,source_company,employee_name));
CREATE INDEX IF NOT EXISTS idx_social_month_employee ON social_security_records(payroll_month,employee_id);
CREATE TABLE IF NOT EXISTS housing_fund_records(id INTEGER PRIMARY KEY AUTOINCREMENT,batch_id INTEGER NOT NULL REFERENCES import_batches(batch_id),payroll_month TEXT NOT NULL,source_company TEXT NOT NULL,employee_name TEXT NOT NULL,employee_id TEXT REFERENCES employees(employee_id),fund_base TEXT,employer_amount TEXT,employee_amount TEXT,source_sheet TEXT,source_row INTEGER,UNIQUE(batch_id,source_company,employee_name));
CREATE INDEX IF NOT EXISTS idx_fund_month_employee ON housing_fund_records(payroll_month,employee_id);
CREATE TABLE IF NOT EXISTS validation_issues(issue_id INTEGER PRIMARY KEY AUTOINCREMENT,batch_id INTEGER NOT NULL REFERENCES import_batches(batch_id),severity TEXT NOT NULL,issue_code TEXT NOT NULL,message TEXT NOT NULL,source_sheet TEXT,source_cell TEXT,source_company TEXT,employee_name TEXT,field_name TEXT,resolved INTEGER NOT NULL DEFAULT 0,resolution_note TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE INDEX IF NOT EXISTS idx_issues_batch_severity ON validation_issues(batch_id,severity,resolved);
CREATE TABLE IF NOT EXISTS system_settings(setting_key TEXT PRIMARY KEY,setting_value TEXT NOT NULL,updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
"""

class Database:
    def __init__(self,path:Path|str)->None: self.path=Path(path)
    def connect(self)->sqlite3.Connection:
        self.path.parent.mkdir(parents=True,exist_ok=True); c=sqlite3.connect(self.path); c.row_factory=sqlite3.Row; c.execute("PRAGMA foreign_keys=ON"); return c
    def initialize(self)->None:
        with self.connect() as c: c.executescript(SCHEMA)
    @contextmanager
    def transaction(self)->Iterator[sqlite3.Connection]:
        c=self.connect()
        try:
            yield c; c.commit()
        except Exception:
            c.rollback(); raise
        finally: c.close()
