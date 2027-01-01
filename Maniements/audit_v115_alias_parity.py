import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'base'/'Maniements'))
from engine import observed_rank,frcard
rows=[json.loads(line)['aliases'] for line in Path(sys.argv[1] if len(sys.argv)>1 else 'keyboard.log').read_text().splitlines() if line.startswith('{"aliases"')][0]
for token,value in rows:
 try:expected=frcard(observed_rank(token))
 except ValueError:expected=None
 assert value==expected,(token,value,expected)
print('PASS',len(rows),'aliases/invalid inputs: JS and native Python identical')
