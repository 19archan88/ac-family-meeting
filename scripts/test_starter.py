"""Observable routing, offline source integrity and no family-state side effects."""
import base64
import hashlib
import html
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import shutil
from unittest.mock import patch
from build_toolkit import build_all, ROOT
from starter_context import plan


class StarterTests(unittest.TestCase):
    def test_first_family_can_prepare_without_profile(self):
        result=plan('first','prepare','session',known_members=True,known_age=True)
        self.assertEqual(result['questions'],[])
        self.assertEqual([r['id'] for r in result['resources']],['first-meeting','family-handbook'])
        self.assertFalse(result['profile_required_for_guidance'])
        self.assertFalse(result['family_state_writes'])

    def test_existing_history_never_restarts_first_meeting(self):
        result=plan('first',has_history=True,known_members=True,known_age=True)
        self.assertEqual(result['stage'],'ongoing')
        self.assertEqual(result['resources'][0]['id'],'weekly-meeting')
        self.assertEqual(result['questions'],[])

    def test_transcript_work_precedes_resources(self):
        result=plan('unknown','analyze')
        self.assertEqual(result['priority'],'analyze_material_first')
        self.assertEqual(result['offer_timing'],'after_analysis')
        self.assertEqual(result['questions'],[])
        self.assertEqual(result['resources'][0]['id'],'weekly-meeting')

    def test_unknown_stage_asks_only_entry_question(self):
        result=plan()
        self.assertEqual(len(result['questions']),1)
        self.assertEqual(result['resources'],[])
        self.assertIn('第一次',result['questions'][0])

    def test_declined_or_offered_materials_are_not_pushed_again(self):
        for choice in ('offered','declined'):
            result=plan('ongoing',guidance=choice,known_members=True,known_age=True)
            self.assertEqual(result['resources'],[])
            self.assertEqual(result['questions'],[])

    def test_known_information_is_not_requested_again(self):
        one=plan('first',known_members=True)
        self.assertEqual(len(one['questions']),1)
        self.assertNotIn('有哪些人',one['questions'][0])
        self.assertNotIn('生日',one['questions'][0])
        for kwargs in ({'stage':'bad'},{'storage':'bad'}):
            with self.assertRaises(ValueError):plan(**kwargs)

    def test_rebuilt_sources_and_default_print_resources(self):
        with tempfile.TemporaryDirectory() as folder:
            destination=Path(folder)
            results=build_all(destination)
            self.assertEqual(len(results),3)
            self.assertEqual({p.suffix for p in destination.iterdir()},{'.html','.md'})
            for result in results:
                slug=result['id']
                self.assertEqual(Path(result['source']).read_bytes(),(ROOT/'assets/toolkit'/(slug+'.md')).read_bytes())
                page=Path(result['html']).read_text(encoding='utf-8')
                if slug=='family-handbook':
                    self.assertIn('id="export-pdf"',page)
                    self.assertIn('window.print()',page)
                else:
                    self.assertIn(slug+'.pdf',page)
                self.assertTrue((ROOT/'assets/toolkit'/(slug+'.pdf')).is_file())
                self.assertIn(slug+'.docx',page)
                self.assertNotRegex(page,r'<(?:script|img)[^>]+src="https?://')
        resources=plan('first')['resources']
        for resource in resources:
            self.assertEqual(resource['default_formats'],['pdf','word'])
            for key in ('pdf','word','html','markdown'):self.assertTrue(Path(resource[key]).is_file())

    def test_changed_source_or_print_file_is_not_offered_as_verified(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            assets=root/'assets/toolkit'
            shutil.copytree(ROOT/'assets/toolkit',assets)
            with patch('starter_context.ROOT',root):
                self.assertTrue(plan('first')['resources'])
                source=assets/'content.json';original=source.read_bytes()
                source.write_bytes(original+b' ')
                with self.assertRaises(ValueError):plan('first')
                source.write_bytes(original)
                (assets/'first-meeting.pdf').write_bytes(b'changed')
                with self.assertRaises(ValueError):plan('first')

    def test_cli_works_from_empty_working_directory_without_creating_history(self):
        with tempfile.TemporaryDirectory() as folder:
            result=subprocess.run([sys.executable,'-X','utf8',str(ROOT/'scripts/starter_context.py'),
                '--stage','first','--storage','session','--known-members','--known-age'],cwd=folder,capture_output=True,text=True,encoding='utf-8')
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(json.loads(result.stdout)['questions'],[])
            self.assertEqual(list(Path(folder).iterdir()),[])


if __name__=='__main__':
    unittest.main()
