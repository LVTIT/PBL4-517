"""No network, credentials or live messages."""
import unittest
from unittest.mock import patch

from scanner.systemd import demo8081 as demo


class DemoSwitchTests(unittest.TestCase):
    @patch.object(demo, 'metadata')
    def test_both_group_names_required(self, read):
        for groups, expected in [
            ('launch-wizard-1', False), (demo.GROUP, False),
            ('launch-wizard-1\n' + demo.GROUP + '-other', False),
            (demo.GROUP + '\nlaunch-wizard-1', True),
        ]:
            read.side_effect = ['fake', groups]
            self.assertEqual(demo.attached(), expected)
        read.side_effect = TimeoutError
        self.assertFalse(demo.attached())

    def test_repeat_on_off_no_duplicate_or_false_closed(self):
        tracker = demo.Changes()
        for _ in range(2):
            self.assertIsNone(tracker.observe('filtered'))
            self.assertIn('OPEN', tracker.observe('open'))
            self.assertIsNone(tracker.observe('open'))
            self.assertIsNone(tracker.observe('filtered'))
            self.assertIsNone(tracker.observe('open'))
            self.assertIsNone(tracker.observe('filtered'))
            alert = tracker.observe('filtered')
            self.assertIn('FILTERED', alert)
            self.assertNotIn('CLOSED', alert)

    def test_errors_do_not_count_as_closure(self):
        tracker = demo.Changes()
        self.assertIn('OPEN', tracker.observe('open'))
        self.assertIsNone(tracker.observe('closed'))
        self.assertIsNone(tracker.observe('error'))
        self.assertIsNone(tracker.observe('closed'))
        self.assertIn('CLOSED', tracker.observe('closed'))
