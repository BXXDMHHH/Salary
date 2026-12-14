"""企业工资核算管理系统入口。"""
import argparse
import sys
from core.config import get_database_path
from core.database import Database


def main() -> int:
    parser=argparse.ArgumentParser(description="企业工资核算管理系统")
    parser.add_argument("--init-db",action="store_true",help="初始化 SQLite 数据库")
    args=parser.parse_args()
    path=get_database_path(); Database(path).initialize()
    if args.init_db:
        print(f"数据库初始化成功：{path}"); return 0
    try:
        from PySide6.QtWidgets import QApplication
        from app.main_window import MainWindow
    except ImportError:
        print("尚未安装 PySide6，请执行 pip install -r requirements.txt",file=sys.stderr); return 2
    app=QApplication(sys.argv); window=MainWindow(); window.show(); return app.exec()

if __name__=="__main__": raise SystemExit(main())
