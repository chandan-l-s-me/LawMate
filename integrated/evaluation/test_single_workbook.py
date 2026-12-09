"""Regression checks for the single-workbook evaluation contract."""
import unittest
import tempfile
from pathlib import Path
import sys
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from single_workbook_evaluation import load_source,score_rankings,dcg
from single_source_ranker import SingleSourceRanker,rerank
from learned_reranker import query_hash

class EvaluationContract(unittest.TestCase):
    def test_column_isolation_and_fold_filter(self):
        with tempfile.TemporaryDirectory() as d:
            source=Path(d)/'source.xlsx';key=Path(d)/'key.csv'
            pd.DataFrame(dict(pair_id=[1,2],fir_code=['F1','F2'],judgment_code=['J1','J2'],doc_id=['a','b'])).to_csv(key,index=False)
            sheet=pd.DataFrame(dict(pair_id=[1,2],fir=['F1','F2'],judgment=['J1','J2'],GRADE=[3,'invalid heldout'],Rating=['ignored','ignored']))
            sheet.to_excel(source,sheet_name='Part A - judgments',index=False)
            gold,_=load_source('GRADE',source,key,firs={'F1'})
            self.assertEqual(gold.grade.tolist(),[3])
            with self.assertRaises(ValueError):load_source('GRADE',source,key)
            sheet.loc[0,'GRADE']=None
            sheet.to_excel(source,sheet_name='Part A - judgments',index=False)
            gold,_=load_source('GRADE',source,key,firs={'F1'})
            self.assertTrue(gold.empty)
    def test_metrics_and_empty_runs(self):
        gold=pd.DataFrame(dict(fir_code=['F1']*3,doc_id=['a','b','c'],grade=[3,2,0],relevant=[True,True,False]))
        runs=[dict(fir_code='F1',condition='full',method='M')]
        ranks=pd.DataFrame([dict(**runs[0],doc_id='b',rank=1)])
        result=score_rankings(ranks,gold,runs).set_index('k')
        self.assertAlmostEqual(result.loc[3,'precision'],1/3)
        self.assertAlmostEqual(result.loc[5,'precision'],1/5)
        self.assertAlmostEqual(result.loc[3,'ndcg'],3/dcg([3,2,0]))
        self.assertEqual(result.loc[3,'recall'],.5)
        self.assertEqual(score_rankings(ranks.iloc[:0],gold,runs).precision.sum(),0)
        with self.assertRaises(ValueError):score_rankings(pd.concat([ranks,ranks]),gold,runs)
        with self.assertRaises(ValueError):score_rankings(ranks.assign(doc_id='unknown'),gold,runs)
    def test_training_and_inference_guards(self):
        with self.assertRaises(ValueError):
            SingleSourceRanker('grade_ridge',2).fit(np.ones((2,2)),[1,3],['F1','F2'],['F2'])
        bundle=dict(grade_column='GRADE',condition='full',training_query_hashes=[query_hash('seen')])
        with self.assertRaises(ValueError):rerank(bundle,'seen',[],'full')
        with self.assertRaises(ValueError):rerank(bundle,'new',[],'masked')
        with self.assertRaises(ValueError):rerank(dict(bundle,grade_column='Rating'),'new',[],'full')
if __name__=='__main__':unittest.main()
