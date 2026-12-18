import json,sys
for i in sys.argv[1:]:
 a=json.load(open('work/'+i+'/audit.json'));print(i,[(k,len(v) if type(v)==list else v) for k,v in a.items() if k!='open']);print(a['shorts'][:5]);print(a['clearance'][:4]);print(*a['open'])
