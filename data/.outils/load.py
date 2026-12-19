import openpyxl,re,pickle
from openpyxl.utils import get_column_letter as L
wb=openpyxl.load_workbook('/home/clemdup7/Documents/arbre/Arbre Généalogique Laurent DUPIN_ version 1 - 03-2021.xlsx')
data={}
for ws in wb.worksheets[2:]:
    d={}
    for row in ws.iter_rows():
        for c in row:
            x=c.border
            b=''.join(k for k,s in (('L',x.left),('R',x.right),('T',x.top),('B',x.bottom)) if s and s.style)
            v=c.value
            if v is not None and not isinstance(v,str): v=str(v)
            if v is not None and v.strip()=='' : v=None
            if v or b: d[(c.row,c.column)]=(v,b)
    data[ws.title]=d
pickle.dump(data,open('grid.pkl','wb'))
