from openpyxl import Workbook
from shared.excel_reader import ExcelReader
from shared.excel_recognizer import ExcelHeaderRecognizer,normalize_header,classify_non_employee_row

def make_book(path,shifted=False,merged=False,unknown=False):
    wb=Workbook(); ws=wb.active; ws.title="社保公积金明细"
    if shifted:ws.append(["导出标题"]); ws.append(["模拟日期"])
    if merged:
        ws.merge_cells("A1:A2"); ws["A1"]="公司"; ws.merge_cells("B1:B2"); ws["B1"]="姓名"; ws.merge_cells("C1:D1"); ws["C1"]="单位承担部分"; ws["C2"]="单位养老保险费"; ws["D2"]="单位医疗保险费"; ws["E1"]="个人养老保险费"; ws["F1"]="个人医疗保险费"
    else:
        headers=["公司","姓\n名","单位养老保险费","单位医疗保险费","个人养老保险费","个人医疗保险费"]
        if unknown:headers.append("未识别说明列")
        for i,h in enumerate(headers,1):ws.cell(3 if shifted else 1,i,h)
    wb.save(path); wb.close()
def test_normalize():assert normalize_header(" 姓\n 名\u200b ")=="姓名"
def test_shifted(tmp_path):
    p=tmp_path/"s.xlsx";make_book(p,shifted=True);r=ExcelHeaderRecognizer().recognize(ExcelReader().read(p).sheets[0]);assert r.header_rows==(3,) and r.column_mapping["employee_name"]==2
def test_merged(tmp_path):
    p=tmp_path/"m.xlsx";make_book(p,merged=True);r=ExcelHeaderRecognizer().recognize(ExcelReader().read(p).sheets[0]);assert r.column_mapping["company"]==1 and r.column_mapping["employee_name"]==2 and r.column_mapping["employer_pension"]==3 and r.column_mapping["employer_medical"]==4
def test_unknown(tmp_path):
    p=tmp_path/"u.xlsx";make_book(p,unknown=True);r=ExcelHeaderRecognizer().recognize(ExcelReader().read(p).sheets[0]);assert 7 in r.unknown_columns and r.warnings
def test_non_employee_rows():
    assert classify_non_employee_row(("养老保险费率","8%"))=="rate_note";assert classify_non_employee_row(("公司小计",100))=="subtotal";assert classify_non_employee_row(("合计",300))=="total";assert classify_non_employee_row(("张三",100)) is None
