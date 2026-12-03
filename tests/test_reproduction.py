from pathlib import Path
import hashlib
import sys
import unittest
import json

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'analysis'))
from reproduce_margins import analyze, load_jsonl
from reproduce_paper_tables import make_tables

class PaperReproductionTests(unittest.TestCase):
    def test_six_exact_row_counts(self):
        counts={'data/qwen/qwen_harmonized_robustness_v1.jsonl':256,
                'data/gemma/gemma_harmonized_robustness_v1.jsonl':256,
                'data/phi/phi_factorial_confirmatory_v1.jsonl':512,
                'data/mistral/mistral_factorial_confirmatory_v1.jsonl':512,
                'data/qwen/v062_geometry_localization_4k8k.jsonl':768,
                'data/gemma/v072_gemma_geometry_localization_4k8k.jsonl':768}
        for file,n in counts.items():
            with self.subTest(file=file):
                self.assertEqual(len(load_jsonl(ROOT/file)),n)
    def test_margin_effects_and_bootstrap_intervals(self):
        results=analyze(ROOT)
        self.assertEqual(len(results),46)
        gemma=results[(results.experiment=='gemma_harmonized')&(results.effect=='position_effect_canonical_ids')]
        self.assertAlmostEqual(float(gemma.iloc[0]['mean']),-10.66650390625)
    def test_accuracy_and_token_ratios(self):
        tables=make_tables(ROOT)
        t2=tables['table2_accuracy']
        obs=t2[(t2.model=='Gemma')&(t2.condition=='CE')].iloc[0].accuracy_percent
        self.assertAlmostEqual(obs,21.875)
        t4=tables['table4_token_inflation']
        ob=t4[(t4.model=='Qwen')&(t4.language=='en')].iloc[0]
        self.assertAlmostEqual(float(ob.FE_to_CC_mean),1.641,places=3)
        self.assertEqual(len(tables['table6_language_by_length']),16)
        self.assertEqual(len(tables['table7_leave_one_trial_out']),24)
    def test_manifest(self):
        lines=(ROOT/'CHECKSUMS.sha256').read_text().splitlines()
        for line in lines:
            digest,p=line.split('  ',1)
            with self.subTest(path=p):
                self.assertEqual(hashlib.sha256((ROOT/p).read_bytes()).hexdigest(),digest)

if __name__=='__main__': unittest.main()
