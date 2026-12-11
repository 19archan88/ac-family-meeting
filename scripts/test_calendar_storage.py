"""Invalid calendars cannot overwrite an existing profile or claim readiness."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from profile_store import update_profile, read_profile, status
from meeting_context import period_context
from datetime import date


class CalendarStorageTests(unittest.TestCase):
    def profile(self):
        return {'timezone': 'UTC', 'children': [{'id': 'child-a', 'alias': '示例'}],
                'family_members': [{'id': 'adult-a'}],
                'onboarding': {'acknowledged': True,
                               'decisions': {'age': 'deferred', 'school': 'deferred'}},
                'semesters': [{'key': 'a', 'start': '2030-01-01', 'end': '2030-06-30'}]}

    def test_invalid_calendar_preserves_saved_profile(self):
        cases = [
            [{'key': 'a', 'start': '2030-01-01', 'end': '2030-06-30'},
             {'key': 'b', 'start': '2030-06-30', 'end': '2030-12-31'}],
            [{'key': 'a', 'start': '2030-07-01', 'end': '2030-01-01'}],
            [{'key': 'a', 'start': '2030-02-30', 'end': '2030-07-01'}],
            [{'key': 'a', 'start': '2030-01-01'}],
            [{'key': 12, 'start': '2030-01-01', 'end': '2030-07-01'}],
            [{'key': 'a', 'start': '2030-01-01', 'end': '2030-03-01'},
             {'key': 'a', 'start': '2030-04-01', 'end': '2030-06-01'}],
            'invalid', {}, 0,
        ]
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder)
            update_profile(archive, self.profile(), confirmed=True)
            path = archive/'FAMILY-profile.json'
            before = path.read_bytes()
            for semesters in cases:
                with self.subTest(semesters=semesters), self.assertRaises(ValueError):
                    update_profile(archive, {'semesters': semesters}, confirmed=True)
                self.assertEqual(path.read_bytes(), before)
                invalid = deepcopy(self.profile())
                invalid['semesters'] = semesters
                with self.assertRaises(ValueError):
                    status(invalid)

    def test_invalid_first_save_does_not_create_profile(self):
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder)/'new'
            value = self.profile()
            value['semesters'] = [{'key': 'broken'}]
            with self.assertRaises(ValueError):
                update_profile(archive, value, confirmed=True)
            self.assertFalse(archive.exists())

    def test_valid_update_and_unknown_calendar_keep_existing_semantics(self):
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder)
            update_profile(archive, self.profile(), confirmed=True)
            for value in (None, [], [{'key': 'b', 'start': '2030-07-01', 'end': '2030-12-31'}]):
                saved = update_profile(archive, {'semesters': value}, confirmed=True)
                self.assertEqual(read_profile(archive), saved)
                self.assertTrue(status(saved)['ready'])
                actual = period_context(date(2030, 7, 1), saved['semesters'] or [])
                self.assertEqual(actual['semester'], value[0] if value else None)


if __name__ == '__main__':
    unittest.main()
