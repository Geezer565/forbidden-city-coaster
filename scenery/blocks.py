import xml.etree.ElementTree as ET, numpy as np,sys,collections
from pathlib import Path
import gzip
import shapely as sh
with gzip.open(Path(__file__).with_name("surroundings.osm.gz")) as stream:
 root=ET.parse(stream)
def coord(n):
 x=(float(n.get('lon'))-116.3972)*85500+548.4
 y=(float(n.get('lat'))-39.91635)*111034-42.5
 return x*.99931+y*.037,-x*.037+y*.99931
ns={n.get('id'):coord(n) for n in root.findall('node')}
def read(w):
 tags={c.get('k'):c.get('v') for c in w.findall('tag')}
 a=np.array([ns[p.get('ref')] for p in w.findall('nd')])
 return tags,a
ways={w.get('id'):read(w) for w in root.findall('way')}
if __name__=='__main__':
 print(len(ways),sh.__version__)
 print(collections.Counter(t.get('highway','') for t,a in ways.values()).most_common(15))
 print(collections.Counter(t.get('building') for t,a in ways.values()).most_common(15))
 for t,a in ways.values():
  if t.get('name') in '景山公园 景山前街 故宫博物院 万春亭 端门 万春楼 故宫 角楼 景山 乾清宫 午门 太和殿 中海 中南海 北海 神武门 太庙 筒子河'.split() or (t.get('natural')=='water' and np.ptp(a,axis=0).max()>280):
   print(t.get('name'),t.get('building'),t.get('highway'),a.min(0).round(1),a.max(0).round(1))
