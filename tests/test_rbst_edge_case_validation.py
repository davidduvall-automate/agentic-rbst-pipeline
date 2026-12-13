"""Regression coverage for EC-N.M source support; no Jira access required."""
import copy
import importlib.util
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('rbst_validator',ROOT/'.claude/skills/validate-rbst-artifacts/scripts/validate.py')
v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)

def case(edge=False):
 return dict(id='EC-001' if edge else 'TC-001',title='Agent Operations - Verify Saved Configuration Is Retained',priority='Minor',xray_test_type='FUNCTIONAL',labels=['@edge-case' if edge else '@requirement','@functional','@EpicAISystemsAI','@EAS-4214'],user_group='Admin',linked_work_item='EAS-4214',preconditions='',gherkin_scenario_ids=['SCN-1'],requirement_ids=[] if edge else ['1.1'],requirement_test_case_ids=['EC-1.1'] if edge else ['1.1.1'],steps=[dict(step_number=i+1,phase=p,action=a,expected_result=e) for i,(p,a,e) in enumerate([('arrange','Navigate to Agent Operations','Agent Operations is displayed'),('act','Save the configuration','The configuration is saved'),('assert','Verify the saved configuration','The saved values are displayed')])])
def schema_errors(c):
 errors=[];v._validate_schema({'ticket':'EAS-4214','cases':[c]},'test_cases','source',errors);return errors
class EdgeSourceTests(unittest.TestCase):
 def test_regular_and_edge_sources_pass(self):
  for c in [case(),case(True)]:
   self.assertEqual([],schema_errors(c))
   errors=[];v._validate_test_cases({'cases':[c]},'EAS-4214',None,errors,[]);self.assertEqual([],errors)
 def test_regular_case_cannot_omit_requirement(self):
  c=case();c['requirement_ids']=[];self.assertTrue(schema_errors(c))
 def test_edge_cannot_invent_requirement_mapping(self):
  c=case(True);c['requirement_ids']=['1.1'];self.assertTrue(schema_errors(c))
 def test_namespace_and_category_mismatches_fail(self):
  for edge in [False,True]:
   c=case(edge);c['requirement_test_case_ids']=case(not edge)['requirement_test_case_ids'];self.assertTrue(schema_errors(c))
   c=case(edge);c['labels'][0]='@requirement' if edge else '@edge-case';self.assertTrue(schema_errors(c))
 def test_cross_source_accepts_declared_edge_and_rejects_unknown(self):
  ra=dict(requirements=[dict(requirement_id='1.1',scenario_id='SCN-1',requirement_test_case_ids=['1.1.1'])],detailed_test_cases=[dict(requirement_test_case_id='1.1.1')],edge_cases=[dict(test_case_id='EC-1.1')])
  payload={'cases':[case(),case(True)]};errors=[];v._validate_cross_source(None,ra,None,payload,errors);self.assertEqual([],errors)
  payload['cases'][1]['requirement_test_case_ids']=['EC-99.1'];errors=[];v._validate_cross_source(None,ra,None,payload,errors);self.assertTrue(any('EC-99.1' in e for e in errors))
 def test_missing_edge_declaration_is_rejected(self):
  errors=[];v._validate_cross_source(None,{'requirements':[],'detailed_test_cases':[],'edge_cases':[]},None,{'cases':[case(True)]},errors);self.assertTrue(errors)
if __name__=='__main__':unittest.main()
