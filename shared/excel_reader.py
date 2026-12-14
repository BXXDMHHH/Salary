"""Excel 工作簿只读读取器。"""
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from openpyxl import load_workbook

@dataclass(frozen=True)
class SheetSnapshot:
    title:str
    max_row:int
    max_column:int
    rows:tuple[tuple[Any,...],...]
    merged_ranges:tuple[str,...]

@dataclass(frozen=True)
class WorkbookSnapshot:
    source_path:str
    sheet_names:tuple[str,...]
    sheets:tuple[SheetSnapshot,...]

class ExcelReader:
    SUPPORTED_SUFFIXES={".xlsx",".xlsm"}
    def read(self,path:str|Path)->WorkbookSnapshot:
        p=Path(path)
        if not p.is_file(): raise FileNotFoundError(f"Excel 文件不存在：{p}")
        if p.suffix.lower() not in self.SUPPORTED_SUFFIXES: raise ValueError("当前仅支持 .xlsx 和 .xlsm；.xls 暂不支持")
        wb=load_workbook(p,read_only=False,data_only=False)
        try:
            sheets=tuple(SheetSnapshot(ws.title,ws.max_row,ws.max_column,tuple(tuple(c.value for c in row) for row in ws.iter_rows()),tuple(str(r) for r in ws.merged_cells.ranges)) for ws in wb.worksheets)
            return WorkbookSnapshot(str(p.resolve()),tuple(wb.sheetnames),sheets)
        finally: wb.close()
