"""A usable first report does not require a birthday or school questionnaire."""
import json
from pathlib import Path
import tempfile
import unittest
from profile_store import update_profile, status, require_ready
from deliver_report import mark, finish


class ProgressiveSetupTests(unittest.TestCase):
    def test_minimal_confirmed_family_can_deliver_without_fake_deferrals(self):
        with tempfile.TemporaryDirectory() as folder:
            archive=Path(folder)/'family'
            profile=update_profile(archive,{'children':[{'id':'child-a','alias':'示例孩子'}],
                'family_members':[{'id':'adult-a','alias':'家长'}],'timezone':'UTC',
                'onboarding':{'acknowledged':True}},confirmed=True)
            result=status(profile)
            self.assertFalse(result['ready'])
            self.assertTrue(result['report_ready'])
            self.assertEqual(set(result['later_setup']),{'age','school'})
            self.assertNotIn('decisions',profile['onboarding'])
            require_ready(archive,purpose='report')
            with self.assertRaises(ValueError):require_ready(archive)
            source=archive/'FM-2030-001-2030-05-17.md'
            source.write_text('# 虚构周报\n\n年龄、学籍未知。\n\n## 会议内容审计评估报告\n\n本次未发现需校准的观点。\n',encoding='utf-8')
            receipt=Path(folder)/'receipt.json'
            mark(receipt,'start');mark(receipt,'ready',source)
            before=(archive/'FAMILY-profile.json').read_bytes()
            result=finish(source,receipt,no_archive=True,family_archive=archive)
            self.assertEqual(result['status'],'complete')
            self.assertEqual((archive/'FAMILY-profile.json').read_bytes(),before)
            self.assertFalse((archive/'STATE-latest.json').exists())

    def test_missing_real_acknowledgement_still_blocks_formal_delivery(self):
        with tempfile.TemporaryDirectory() as folder:
            profile=update_profile(folder,{'children':[{'id':'child-a','alias':'示例'}]},confirmed=True)
            self.assertFalse(status(profile)['report_ready'])
            with self.assertRaises(ValueError):require_ready(folder,purpose='report')

    def test_later_information_and_preferences_preserve_existing_profile(self):
        with tempfile.TemporaryDirectory() as folder:
            first=update_profile(folder,{'children':[{'id':'child-a','alias':'示例'}],
                'family_members':[{'id':'adult-a'}],'timezone':'UTC','onboarding':{'acknowledged':True},
                'getting_started':{'materials':{'first_meeting_card':'offered'}}},confirmed=True)
            second=update_profile(folder,{'children':[{'id':'child-a','birth_date':'2023-01-01'}],
                'getting_started':{'materials':{'family_handbook':'requested'}},
                'meeting_practices':{'name':{'value':'示例会议','basis':'用户确认'}}},confirmed=True)
            self.assertEqual(second['family_id'],first['family_id'])
            self.assertEqual(second['children'][0]['alias'],'示例')
            self.assertEqual(second['getting_started']['materials'],{'first_meeting_card':'offered','family_handbook':'requested'})
            self.assertNotIn('decisions',second['onboarding'])
            self.assertTrue(status(second)['report_ready'])


if __name__=='__main__':
    unittest.main()
