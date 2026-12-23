import unittest,json,pathlib,subprocess,sys,hashlib,random,math
from fractions import Fraction as F
D=pathlib.Path(__file__).resolve().parents[1]
load=lambda x:json.loads((D/'data'/(x+'.json')).read_text(encoding='utf-8'))
cases=load('cases');catalog=load('catalog');profiles=load('profiles')
class ResearchTests(unittest.TestCase):
 def test_catalog(self):
  self.assertEqual(len(catalog),115);self.assertEqual(len({x['section'] for x in catalog}),115)
 def test_first_two_chapters(self):
  self.assertEqual({s for r in cases for s in r['sections']},{f'{c}.{i}' for c in (1,2) for i in range(1,9)})
 def test_unique_ids(self):
  ids=[r['id'] for r in cases]+[s['id'] for r in cases for s in r['solutions']]+[s['id'] for r in cases for s in r['operations']]
  self.assertEqual(len(ids),len(set(ids)))
 def test_evidence(self):
  ids={r['id'] for r in cases}
  self.assertTrue(all(r['case_ids'] and set(r['case_ids'])<=ids for r in profiles))
  self.assertTrue(all(set(r['research_case_ids'])<=ids for r in catalog))
 def test_source_status(self):
  self.assertTrue(all(r['source']['pdf_pages'] and r['teaching_review']=='hypothesis_only' for r in cases))
 def test_db_snapshots(self):
  for r in cases:
   for l in r['database_links']:
    self.assertEqual(hashlib.sha256(l['question_snapshot'].encode()).hexdigest(),l['question_sha256'])
    if l['bank']=='aops': self.assertIsNone(l['raw_score']);self.assertIsNone(l['calibrated_score'])
 def test_history(self):
  pages=load('history-pages');self.assertEqual([p['pdf_page'] for p in pages],list(range(1,56)))
  self.assertTrue(all(r['status']=='unverified_reference' for g in load('history-index-candidates') for r in g['references']))
 def test_japan_identity(self):
  for x in map(F,range(1,9)):
   for t in (F(1,3),F(4),F(12,7)):
    self.assertEqual((1+x*t)*(x+t)-x*(1+t)**2,t*(x-1)**2)
 def test_apmo2012_signed_and_boundary(self):
  rng=random.Random(31)
  for n in range(2,10):
   for _ in range(20):
    v=[rng.randint(-4,4) for i in range(n)];den=sum(x*x for x in v)
    if not den:continue
    a=[F(1)-F(2*x*sum(v),den) for x in v] # exact norm-preserving reflection of (1,...,1)
    self.assertEqual(sum(x*x for x in a),n)
    self.assertLessEqual(sum(F(1)/(n-a[i]*a[j]) for i in range(n) for j in range(i+1,n)),F(n,2))
  for n in (4,9):
   a=[math.isqrt(n)]+[0]*(n-1)
   self.assertEqual(sum(F(1,n-a[i]*a[j]) for i in range(n) for j in range(i+1,n)),F(n-1,2))
 def test_apmo2005_rational_reduction(self):
  for x,y in [(F(4),F(4)),(F(2),F(9)),(F(1,2),F(5))]:
   z=64/(x*y);s=x+y+z;q=x*y+y*z+z*x
   self.assertEqual(x/((x+2)*(y+2))+y/((y+2)*(z+2))+z/((z+2)*(x+2)),(q+2*s)/(72+2*q+4*s))
 def test_cmo_cross_terms(self):
  # exact rational unit vectors
  pts=[(F(3,5),F(4,5)),(F(5,13),F(12,13)),(F(-4,5),F(3,5)),(F(0),F(-1))]
  a,b,c,d=F(2),F(2,5),F(1),F(1,5)
  (x1,y1),(x2,y2),(x3,y3),(x4,y4)=pts
  G1=(a*y1+b*y2)**2+(a*x4+b*x3)**2;G2=(c*y3+d*y4)**2+(c*x2+d*x1)**2
  E1=(a*x1-b*x2)**2+(b*y3-a*y4)**2;E2=(d*y1-c*y2)**2+(c*x3-d*x4)**2
  self.assertEqual((G1+E1)/(a*b)+(G2+E2)/(c*d),2*((a*a+b*b)/(a*b)+(c*c+d*d)/(c*d)))
 def test_hardy_difference(self):
  for k in range(1,10):
   u,v=F(7,3),F(2,5);a=k*u-(k-1)*v
   self.assertEqual((k-1)*v*v-k*u*u-(u*u-2*u*a),(k-1)*(u-v)**2)
 def test_hardy_sample(self):
  a=[F(2),F(1,3),F(17),F(1,4),F(7)]
  self.assertLess(sum((sum(a[:k])/k)**2 for k in range(1,len(a)+1)),4*sum(x*x for x in a))
 def test_square_recycling(self):
  for a,b,c,d in [(F(1),F(2),F(3),F(4)),(F(2,3),F(4),F(5,7),F(3,2))]:
   t=a*b+b*c+c*d+d*a
   self.assertEqual(t*t,(a*a+c*c)*(b*b+d*d)+2*(a*b+c*d)*(a*d+b*c)+4*a*b*c*d)
 def test_cps_witness(self):
  a=c=math.sqrt(5/2);s=math.sqrt(41/5);delta=math.sqrt(9/5);b=(s+delta)/2;d=(s-delta)/2
  self.assertAlmostEqual(a*b*c*d,4);self.assertAlmostEqual(a*a+b*b+c*c+d*d,10);self.assertAlmostEqual((a+c)*(b+d),math.sqrt(82))
 def test_turkey_witness(self):
  a,b,c,d=(27/2)**.25,6**.25,math.sqrt(3/2),1
  self.assertAlmostEqual((a*a+b*b+2*c*c+3*d*d)*(2*a*a+3*b*b+6*c*c+6*d*d)/((a+b)**2*(c+d)**2),6)
 def test_imosl2018_witness(self):
  a=[1,49,1,49]
  self.assertAlmostEqual(sum((a[i]/(a[(i+1)%4]+7))**(1/3) for i in range(4)),8/(7**(1/3)))
 def test_cwmi_witness(self):
  for k in (1,2,5,10):
   j=10//k;t=F(10,10+k*k);m=1-t
   self.assertEqual(j*m,k*t);self.assertEqual(j*j*m+k*k*t,10)
 def test_imo2012_strict(self):
  for n in range(3,13):
   self.assertLess(F(1,math.factorial(n-1)),1)
   q=F(1)
   for k in range(2,n+1):q*=F(k**k,(k-1)**(k-1))
   self.assertEqual(q,n**n)
 def test_zhautykov_limit(self):
  for eps in (1e-12,1e-16):
   a=[x for i in range(1,1010) for x in (1+i*eps,i*eps)]+[1+math.sqrt(eps)]
   s=sum(a[i]/abs(a[(i+1)%2019]-a[(i+2)%2019]) for i in range(2019))
   self.assertGreater(s,1010);self.assertLess(s,1010.01)
 def cli(self,*args):
  import io,contextlib,importlib.util
  spec=importlib.util.spec_from_file_location("research_cli",D/"scripts"/"inequality_research.py")
  m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
  with contextlib.redirect_stdout(io.StringIO()) as buf: m.main(list(args))
  return json.loads(buf.getvalue())
 def test_cli_section(self):
  self.assertEqual(len(self.cli('section','1.1')['cases']),5)
 def test_cli_compare(self):
  self.assertEqual(len(self.cli('compare','moscow1990')[0]['solutions']),2)
 def test_cli_search(self):
  self.assertTrue(self.cli('search','主动选择平方分子'))
  self.assertTrue(all(r['application_level']=='basic' for r in self.cli('search','--level','basic')))
 def test_cli_history(self):
  self.assertTrue(self.cli('history','Vieta')['items'])
 def test_cli_stats(self):
  self.assertEqual(self.cli('stats')['cases'],28)
if __name__=='__main__':unittest.main(verbosity=2)
