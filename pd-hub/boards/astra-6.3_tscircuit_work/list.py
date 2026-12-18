import json
for m in json.load(open('design/hub.json'))['parts']:
 if m['ref'][0] in 'URJZYQDL' or (m['ref'][0]=='C' and m['pins'][1]['net']!='GND'):
  print(m['ref'],m['x'],m['y'],m['value'],m['pins'][0]['net'],m['pins'][1]['net'])
