import unittest,json,pathlib,math,itertools,subprocess,sys,hashlib,sqlite3
from contextlib import closing
from fractions import Fraction as F
R=pathlib.Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0,str(R/'src'))
from olympiad_kb import store, paths
def load(n):
 if n=='cases':return store.load_cases()
 if n=='catalog':return store.load_sections()
 if n=='crosswalk':return json.loads((paths.INEQUALITIES/'crosswalk/source-labels.json').read_text(encoding='utf-8'))
 mp={'method-research-v19':'method-research.json','body-headings-v19':'audit/body-headings-v19.json'}
 return json.loads((paths.INEQUALITIES/mp[n]).read_text(encoding='utf-8'))
C=load('cases'); B={x['id']:x for x in C}; A=load('catalog'); X=load('crosswalk')
class Revision(unittest.TestCase):
 def test_counts(self):
  self.assertEqual(len(C),246); self.assertEqual(len(A),115)
  self.assertEqual(sum(len(c['solutions']) for c in C),289)
  self.assertEqual(sum(len(c['operations']) for c in C),723)
  self.assertEqual(sum('four_dimensions'in o for c in C for o in c['operations']),723)
 def test_links(self):
  for c in C:
   for sec in c['sections']:
    self.assertIn(c['id'],next(s for s in A if s['id']==sec)['research_case_ids'])
   for s in c['solutions']:
    self.assertTrue(set(s.get('operation_ids',[])) <= {o['id'] for o in c['operations']})
  self.assertEqual(len({s['id'] for c in C for s in c['solutions']}),289)
 def test_indicator(self):
  for u,v in itertools.product(range(-5,6),repeat=2):
   self.assertEqual(abs(u-v),sum(abs(int(u>t)-int(v>t)) for t in range(-5,5)))
  o=B['ineq.v16.polish1999']['operations'][0]
  self.assertIn('1_{u>t}',o['mathematical_content']);self.assertEqual(o['mathematical_content'],o['four_dimensions']['operation'])
 def test_schur(self):
  for a,b,c in itertools.product(range(1,9),repeat=3):
   A=a*a+b*b+c*c;p=a+b+c;D=b*c*(b+c-a)+c*a*(c+a-b)+a*b*(a+b-c)
   q=a*a*(a-b)*(a-c)+b*b*(b-c)*(b-a)+c*c*(c-a)*(c-b)
   self.assertEqual(A*A-p*D,q);self.assertGreaterEqual(q,0)
   self.assertEqual(q==0,a==b==c)
 def test_angle(self):
  for n in range(3,100,2):
   self.assertLessEqual(math.sin(math.pi/(2*n))**2,1/(n+1)+1e-12)
   z=[complex(math.cos((n-1)*k*math.pi/n),math.sin((n-1)*k*math.pi/n))/(2*math.cos(math.pi/(2*n))) for k in range(n)]
   self.assertAlmostEqual(min(abs(z[(k+1)%n]-z[k]) for k in range(n)),1)
   self.assertAlmostEqual(sum(abs(v)**2 for v in z),n/(4*math.cos(math.pi/(2*n))**2))
 def test_power(self):
  vals=[F(i,4) for i in range(-4,5)]
  for a,b,c in itertools.product(vals,repeat=3):
   if 1+2*a*b*c<a*a+b*b+c*c:continue
   for n in range(1,7):self.assertGreaterEqual(1+2*(a*b*c)**n,a**(2*n)+b**(2*n)+c**(2*n))
 def test_area(self):
  for u,a in itertools.product([F(i,10) for i in range(10)],repeat=2):
   v=u+a
   self.assertEqual((v**3-u**3)/3-a*u*v,a**3/3)
 def test_equality(self):
  for k in range(2,8):
   x=[F(1,k)]*(k*k)
   self.assertEqual(sum(x[:k]),1);self.assertEqual(sum(v*v for v in x),1);self.assertEqual(sum(x),k)
   self.assertLess(sum(v**3 for v in x),1)
 def test_rank_sharpness(self):
  for n in range(1,8):
   a=[F(1,i) for i in range(1,n+1)]
   maxima=[F(0)]*n
   for b in itertools.permutations(a):
    for j,v in enumerate(sorted((x+y for x,y in zip(a,b)),reverse=True)):maxima[j]=max(maxima[j],v)
   self.assertEqual(maxima,[F(1,(m+1)//2)+F(1,(m+2)//2) for m in range(1,n+1)])
 def test_hardy(self):
  a=[1/math.sqrt(i) for i in range(1,10001)];s=0;num=0
  for i,v in enumerate(a,1):s+=v;num+=(s/i)**2
  ratio=num/sum(v*v for v in a)
  self.assertTrue(2.5<ratio<4)
 def test_method_formulas(self):
  for x in itertools.product(range(-2,3),repeat=4):
   self.assertEqual(sum(min(i+1,j+1)*x[i]*x[j] for i in range(4) for j in range(4)),sum(sum(x[k:])**2 for k in range(4)))
  for a,b in itertools.product([F(1,3),F(1),F(2),F(5)],repeat=2):
   c=1/(a*b);self.assertEqual(1/(1+a+a*b)+1/(1+b+b*c)+1/(1+c+c*a),1)
  self.assertEqual(len(load('method-research-v19')),32)
 def test_db(self):
  with closing(sqlite3.connect(paths.SOURCES/'databases'/'shuzhimi.db')) as db:
   for cid,sid in [('ineq.v18.gaolian2025p2','加试:843'),('ineq.v11.usamo2017','加试:2648')]:
    l=next(l for l in B[cid]['database_links'] if l['source_id']==sid)
    row=db.execute('select question,raw_score from questions where source_id=?',(sid,)).fetchone()
    self.assertEqual(hashlib.sha256(row[0].encode()).hexdigest(),l['question_sha256']);self.assertEqual(row[1],l['raw_score'])
 def test_heading_index(self):
  H=load('body-headings-v19');self.assertEqual(len(H),824)
  self.assertEqual(len({h['section'] for h in H}),115)
  self.assertTrue(all(h['case_ids']==[] or set(h['case_ids'])<=set(B) for h in H))
 def test_cli(self):
  def call(*a):return json.loads(subprocess.check_output([sys.executable,str(R/'kb.py'),'research',*a],text=True,encoding='utf-8'))
  self.assertEqual(len(call('methods','--section','8.7')),1)
  self.assertEqual(len(call('compare','ineq.v16.ctst2014p17')[0]['solutions']),2)
  self.assertEqual(len(call('compare','ineq.v18.imc2010p5')[0]['solutions']),2)
  self.assertEqual(call('audit')['body_heading_count'],824)
 def test_sources(self):
  sm=store.load_sources_manifest()
  for item in sm['databases']+sm['literature']:
   self.assertTrue((paths.SOURCES/item['path']).is_file())
if __name__=='__main__':unittest.main(verbosity=2)
