from core.database import Database
def test_schema(tmp_path):
 db=Database(tmp_path/"salary.db");db.initialize()
 with db.connect() as c: names={r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
 assert {"employees","employee_mapping","import_batches","social_security_records","housing_fund_records","validation_issues","system_settings"}<=names
def test_init_repeatable(tmp_path):
 db=Database(tmp_path/"salary.db");db.initialize();db.initialize()
