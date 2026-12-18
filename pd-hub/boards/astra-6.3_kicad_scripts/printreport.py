import pymupdf as fitz,re,html
from pathlib import Path
def inline(s):
 s=html.escape(s)
 s=re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',s)
 s=re.sub(r'\[(.*?)\]\((https?://[^)]+)\)',r'<a href="\2">\1</a>',s)
 return re.sub(r'\[(.*?)\]\([^)]+\)',r'\1',s)
def body(s):
 buf=''
 tab=False
 for line in s.splitlines():
  if line.startswith('|---'): continue
  if line.startswith('|'):
   if not tab:buf+='<table>'
   tag='td' if tab else 'th'
   cells=line.strip('|').split('|')
   buf+='<tr>'+''.join('<'+tag+(' style="width:119pt"' if i==0 else '')+'>'+inline(cell)+'</'+tag+'>' for i,cell in enumerate(cells))+'</tr>'
   tab=True
   continue
  if tab:tab=False;buf+='</table>'
  if line.startswith('# '):continue
  if line.startswith('## '):buf+='<h2>'+inline(line[3:])+'</h2>'
  elif line:buf+='<p>'+inline(line)+'</p>'
 return buf
css='''* {font-family:sans-serif;color:#183342} body {margin:0;font-size:11.8pt;line-height:1.34} h2{font-size:15pt;margin:12pt 0 5pt;color:#067870} p{margin:0 0 8pt} a{color:#006764} table{width:100%;font-size:11.5pt;border-spacing:1.3pt;margin:2pt 0 9pt} th,td{vertical-align:top;text-align:left;background:#eff5f6;padding:4pt 6pt} th{background:#163a4d;color:white}'''
d=fitz.open()
for i,(file,name) in enumerate([('Report','USB-C PD hub    /    Design review'),('Control','Control and bring-up')]):
 page=d.new_page(width=640,height=920)
 page.insert_text((36,34),'STRAIT      /      A0                                  HARDWARE ENGINEERING                                            17 DEC 2026',fontname='hebo',fontsize=10,color=(.02,.39,.38))
 page.insert_text((36,70),name,fontname='hebo',fontsize=23,color=(.08,.18,.25))
 page.draw_line((36,83),(604,83),color=(.02,.39,.38),width=1.6)
 print(page.insert_htmlbox(fitz.Rect(36,95,604,878),body(Path('../'+file+'.md').read_text()),css=css))
 page.insert_text((36,897),'PROTOTYPE REVIEW     /     Full-load and USB compliance tests pending',fontsize=9,color=(.11,.3,.4))
 page.insert_text((568,897),'0%d / 02'%(i+1),fontsize=10,fontname='hebo',color=(.02,.39,.38))
d.subset_fonts()
d.save('../Report.pdf',garbage=4,deflate=True)
for i,p in enumerate(d):
 p.get_pixmap(matrix=fitz.Matrix(.84,.84)).save('report%d.png'%i)
