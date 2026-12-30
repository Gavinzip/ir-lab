"""Author labels, source note and explicit fonts in the chart's Edit Data workbook."""
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import sys
import openpyxl
from openpyxl.styles import Font

draft=Path(sys.argv[1])
out=draft.with_suffix('.withdata.pptx')
with ZipFile(draft) as src,ZipFile(out,'w') as dst:
    books=[k for k in src.namelist() if k.endswith('.xlsx')]
    assert len(books)==3
    for k in src.infolist():
        b=src.read(k)
        if k.filename in books:
            book=openpyxl.load_workbook(BytesIO(b))
            sheet=book.active
            assert sheet.max_row==6 and sheet.max_column in (4,6)
            v5=sheet.max_column==6
            sheet['A1']=sheet['C1']='累積學習題數'
            sheet['A8']='Source: IR Lab V34, study/memory_v4/summary.json, W01–W12, grounded answers out of 20. 2026-12-28.'
            if v5:
                sheet['E1']='累積學習題數'
                sheet['A8']='Source: IR Lab V35, study/memory_v5/summary.json, U01–U12, grounded answers out of 20. 2026-12-28.'
                if '標題補排' in str(sheet['D1'].value):
                    sheet['A8']='Source: IR Lab V36, study/memory_v6/summary.json, R01–R12, grounded answers out of 20. 2026-12-28.'
            for col in ('ABCDEF' if v5 else 'ABCD'):
                sheet.column_dimensions[col].width=24
            for row in sheet:
                for cell in row:
                    if cell.value is not None:
                        cell.font=Font(name='Arial Unicode MS',size=12)
            buf=BytesIO()
            book.save(buf)
            b=buf.getvalue()
        dst.writestr(k,b)
out.replace(draft)
