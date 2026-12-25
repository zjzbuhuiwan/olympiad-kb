import unittest,sys,json,math,itertools,tempfile,sqlite3,subprocess
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from olympiad_kb import store,paths,validate
I=paths.INEQUALITIES
C={c['id']:c for c in store.load_cases()}
def read(n):return store.read_json(I/n)
class V23(unittest.TestCase):
 def test_hardy_elementary(self):
  c=C['ineq.v1.korea2005']['sharpness_research']
  self.assertIn('0<ε<2',c['proof']);self.assertIn('24/H_N',c['elementary_proof'])
  s=H=num=0.
  for k in range(1,10001):
   s+=1/math.sqrt(k);H+=1/k;num+=(s/k)**2
   self.assertGreaterEqual(num/H+1e-10,4-24/H)
   self.assertLessEqual(num/H,4+1e-10)
 def test_usamo_equality(self):
  equal=set()
  for a,b,c in itertools.product(range(9),repeat=3):
   d=8-a-b-c
   if d<0:continue
   v=[F(i,2) for i in (a,b,c,d)]
   if sum(v[i]/(v[(i+1)%4]**3+4) for i in range(4))==F(2,3):equal.add(tuple(v))
  self.assertEqual(equal,{(2,2,0,0),(0,2,2,0),(0,0,2,2),(2,0,0,2)})
 def test_imosl_polynomial(self):
  for x in [F(i,20) for i in range(61)]:
   self.assertEqual(4*x**3-x**4-(2*x*x+4*x-3),(x+1)*(3-x)*(x-1)**2)
   self.assertEqual(4*x*x-(4*x**3-x**4),x*x*(x-2)**2)
 def test_bernoulli(self):
  for r in itertools.product([F(0),F(1,2),F(1)],repeat=5):
   self.assertGreaterEqual(math.prod(r),sum(r)-4)
 def test_aczel(self):
  for i,j,x,y in itertools.product(range(1,4),range(1,4),range(4,8),range(4,8)):
   self.assertEqual((x*y-i*j)**2-(x*x-i*i)*(y*y-j*j),(j*x-i*y)**2)
 def test_square_certificate(self):
  for y,z in itertools.product(range(1,8),repeat=2):
   if y!=z:self.assertEqual((F(1,y*y)+F(1,z*z)+F(1,(y-z)**2)-F(4,y*z))*y*y*z*z*(y-z)**2,(y*y-3*y*z+z*z)**2)
 def test_current_audit(self):
  from collections import Counter
  a=read('audit/audit-v23.json');h=read('audit/body-headings-v23.json')
  self.assertEqual(len(a['heading_corrections']),11)
  self.assertEqual(len(a['cross_section_resolutions']),25)
  self.assertEqual(Counter(x['status'] for x in h),{'same_section_case_label':299,'same_section_supplement':14,'unmatched_label':511})
  self.assertEqual(len({x['case_id'] for x in a['cross_section_resolutions']}),24)
  self.assertEqual(len({s['id'] for c in C.values() for s in c['solutions'] if '.v23.s' in s['id']}),14)
 def test_methods(self):
  r=read('method-relations.json')
  self.assertEqual([x['case_id'] for x in r if x['section']=='8.9' and x['relationship']=='direct_application'],['ineq.v15.polish1952'])
  self.assertTrue(any(x['case_id']=='ineq.v15.turkey2022p4' and x['relationship']=='source_section_only' for x in r))
  self.assertEqual(len(read('method-research.json')),36)
 def test_annotations(self):
  ops=[o for c in C.values() for o in c['operations']]
  self.assertEqual(len(ops),723)
  self.assertTrue(all('four_dimensions' in o for o in ops))
  self.assertEqual(sum(all(o['four_dimensions'].get(k) for k in ('knowledge','operation','discovery','understanding')) for o in ops),468)
 def test_snapshot(self):
  sys.path.insert(0,str(ROOT/'tools'))
  import build_release,build_database
  if not paths.DEFAULT_DB.exists():
   build_database.build(paths.SOURCES/'databases/aops.db',paths.SOURCES/'databases/shuzhimi.db',paths.DEFAULT_DB)
  with tempfile.TemporaryDirectory() as d:
   f=Path(d)/'snapshot.sqlite';build_release.build_snapshot(f)
   db=sqlite3.connect(f)
   try:
    self.assertEqual(db.execute('select count(*) from problems').fetchone()[0],22798)
    self.assertEqual(db.execute('select count(*) from inequality_methods').fetchone()[0],36)
    self.assertEqual(db.execute('select count(*) from body_headings').fetchone()[0],824)
    self.assertEqual(db.execute('select count(*) from inequality_method_relations').fetchone()[0],108)
    m=json.loads(db.execute("select data from inequality_methods where id='ineq.v19.method.8.7'").fetchone()[0])
    self.assertEqual(m,next(x for x in read('method-research.json') if x['id']==m['id']))
    self.assertEqual(db.execute('pragma integrity_check').fetchone()[0],'ok')
   finally:
    db.close()
if __name__=='__main__':unittest.main()
