#!/bin/bash
# usage: jlc.sh "keyword" [n]   -> live JLCPCB assembly-parts search (code, MPN, package, stock, base/expand, price, descr)
curl -s -m 30 -X POST -H 'Content-Type: application/json' -d "{\"keyword\":\"$1\",\"currentPage\":1,\"pageSize\":${2:-10}}" "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList/v2" | python3 -I -c "
import json,sys
d=json.loads(sys.stdin.read())
for c in ((d.get('data') or {}).get('componentPageInfo') or {}).get('list') or []:
  print(c['componentCode'],'|',c['componentModelEn'],'|',c['componentBrandEn'],'|',c['componentSpecificationEn'],'| stock',c['stockCount'],'|',c['componentLibraryType'],'|',(c['componentPrices'] or [{}])[0].get('productPrice'),'|',(c.get('describe') or '')[:140],'|',c.get('dataManualUrl') or '')"
