# 企业工资核算管理系统
Windows 本地工资核算桌面软件。当前阶段聚焦社保与公积金 Excel 导入基础设施。

技术栈：Python 3.11+、PySide6、pandas、openpyxl、SQLite、pytest。

当前版本包含项目骨架、SQLite 表结构、Excel 只读读取和多级表头候选识别。**尚未使用真实个税系统 Excel 验证识别器。**

Windows 安装：
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py --init-db
python main.py
```
测试：`python -m pytest -q`。默认数据库：`data/database/salary.db`，可用 SALARY_DB_PATH 覆盖。

原始 Excel 只读；金额使用 Decimal；识别不确定时要求人工确认；历史批次不覆盖。