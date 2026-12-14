"""多级表头候选识别；不确定字段不做猜测映射。"""
from dataclasses import dataclass
from typing import Any
import unicodedata
from openpyxl.utils.cell import range_boundaries
from shared.excel_reader import SheetSnapshot

FIELD_ALIASES={
"company":("公司","单位名称","缴费单位"),"employee_name":("姓名","员工姓名","职工姓名"),
"group_name":("组别","部门组别"),"project_name":("研发项目","项目名称"),
"social_base":("社保缴费基数","社保基数"),
"employer_pension":("单位养老保险费","单位养老","单位基本养老保险"),
"employer_medical":("单位医疗保险费","单位医疗","单位基本医疗保险"),
"employer_unemployment":("单位失业保险费","单位失业"),"employer_injury":("单位工伤保险费","单位工伤"),
"employer_maternity":("单位生育保险费","单位生育"),"employer_social_total":("单位承担社保小计","单位社保小计","单位社保合计"),
"employee_pension":("个人养老保险费","个人养老"),"employee_medical_major":("个人医疗保险费大病统筹","个人医疗保险费","个人医疗","大病统筹"),
"employee_unemployment":("个人失业保险费","个人失业"),"employee_difference":("差额","个人社保差额"),
"employee_social_total":("个人社保小计","个人社保合计"),"fund_base":("公积金缴费基数","公积金基数"),
"employer_fund":("公积金单位承担金额","单位公积金","公积金单位"),"employee_fund":("公积金个人承担金额","个人公积金","公积金个人"),
"employee_deduction_total":("个人代扣合计","代扣合计"),"remark":("备注","说明")}
REQUIRED_FIELDS={"company","employee_name"}

def normalize_header(value:Any)->str:
    if value is None: return ""
    text=unicodedata.normalize("NFKC",str(value))
    return "".join(c for c in text if not c.isspace() and unicodedata.category(c)!="Cf").strip().lower()

@dataclass(frozen=True)
class HeaderRecognition:
    sheet_name:str
    header_rows:tuple[int,...]
    column_mapping:dict[str,int]
    unknown_columns:tuple[int,...]
    missing_required_fields:tuple[str,...]
    confidence:float
    warnings:tuple[str,...]
    @property
    def can_auto_map(self)->bool:
        return not self.missing_required_fields and not self.warnings and self.confidence>=0.8

class ExcelHeaderRecognizer:
    def __init__(self,*,max_header_rows:int=4,scan_rows:int=40)->None:
        self.max_header_rows=max_header_rows; self.scan_rows=scan_rows
        self.alias_to_field={normalize_header(a):f for f,aa in FIELD_ALIASES.items() for a in aa}

    def recognize(self,sheet:SheetSnapshot)->HeaderRecognition:
        best=None; limit=min(sheet.max_row,self.scan_rows)
        for start in range(1,limit+1):
            for depth in range(1,self.max_header_rows+1):
                end=start+depth-1
                if end>limit: break
                mapping,unknown=self._map(sheet,start,end)
                score=len(mapping)*10-len(unknown)*3-(depth-1)*2
                if best is None or score>best[0]: best=(score,tuple(range(start,end+1)),mapping,unknown)
        if best is None or not best[2]:
            return HeaderRecognition(sheet.title,(),{},(),tuple(sorted(REQUIRED_FIELDS)),0.0,("未找到可识别表头，请人工指定表头区域和字段映射。",))
        _,rows,mapping,unknown=best
        missing=tuple(sorted(REQUIRED_FIELDS-mapping.keys()))
        confidence=len(mapping)/max(1,len(mapping)+len(unknown))
        warnings=[]
        if missing: warnings.append("缺少必需字段："+ "、".join(missing))
        if unknown: warnings.append("存在未识别列，需人工确认列位置："+ "、".join(map(str,unknown)))
        return HeaderRecognition(sheet.title,rows,mapping,unknown,missing,confidence,tuple(warnings))

    def _map(self,sheet:SheetSnapshot,start:int,end:int):
        merged={}
        for ref in sheet.merged_ranges:
            min_c,min_r,max_c,max_r=range_boundaries(ref)
            if max_r<start or min_r>end: continue
            top=self._value(sheet,min_r,min_c)
            for r in range(min_r,max_r+1):
                for c in range(min_c,max_c+1): merged[(r,c)]=top
        mapping={}; unknown=[]
        for col in range(1,sheet.max_column+1):
            parts=[]
            for row in range(start,end+1):
                val=normalize_header(merged.get((row,col),self._value(sheet,row,col)))
                if val and val not in parts: parts.append(val)
            matches={self.alias_to_field[p] for p in parts if p in self.alias_to_field}
            if not matches and len(parts)>1:
                joined="".join(parts)
                matches={f for a,f in self.alias_to_field.items() if a==joined}
            if len(matches)==1:
                field=next(iter(matches))
                if field not in mapping: mapping[field]=col
                else: unknown.append(col)
            elif parts: unknown.append(col)
        return mapping,tuple(unknown)

    @staticmethod
    def _value(sheet,row,col):
        if row<1 or col<1 or row>len(sheet.rows) or col>len(sheet.rows[row-1]): return None
        return sheet.rows[row-1][col-1]

def classify_non_employee_row(values:tuple[Any,...])->str|None:
    text=" ".join(normalize_header(v) for v in values if v is not None)
    if not text: return "blank"
    if "小计" in text: return "subtotal"
    if any(t in text for t in ("总计","合计","总额","合计数")): return "total"
    if any(t in text for t in ("费率","缴费比例","单位比例","个人比例")): return "rate_note"
    return None
