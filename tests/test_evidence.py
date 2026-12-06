import copy
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

from core.evidence import manual_evidence, run_check, validate_evidence


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.subject = self.root / "subject.txt"
        self.subject.write_text("ready")

    def check(self, script, **options):
        return run_check(self.root, [sys.executable, "-c", script], ["subject.txt"], **options)

    def test_real_boundary_and_later_edit(self):
        command = "from pathlib import Path; assert Path('subject.txt').read_text() == 'ready'; print('ok')"
        evidence = self.check(command, boundary="filesystem")
        self.assertEqual(evidence["command"], [sys.executable, "-c", command])
        self.assertEqual(evidence["summary"], "ok")
        records = [self.check("assert 1 + 1 == 2"), evidence, manual_evidence("Reviewed file access")]
        validate_evidence(self.root, records, ["filesystem"])
        self.subject.write_text("changed")
        with self.assertRaisesRegex(ValueError, "stale"):
            validate_evidence(self.root, records, ["filesystem"])

    def test_changed_during_run_and_missing_boundary(self):
        record = self.check("from pathlib import Path; Path('subject.txt').write_text('changed')")
        with self.assertRaisesRegex(ValueError, "unstable"):
            validate_evidence(self.root, [record], [])
        record = self.check("assert True")
        with self.assertRaisesRegex(ValueError, "boundary"):
            validate_evidence(self.root, [record], ["storage"])

    def test_nonpassing_and_skipped_cases(self):
        for script, options in [
            ("raise SystemExit(1)", {}), ("print('7 passed, 1 skipped')", {}),
            ("print('OK (skipped=1)')", {}), ("print('done')", {"mocked_subject": True}),
            ("print('done')", {"skipped": True}),
        ]:
            with self.subTest(script=script, options=options), self.assertRaises(ValueError):
                validate_evidence(self.root, [self.check(script, **options)], [])

    def test_observation_and_invalid_records_cannot_pass(self):
        with self.assertRaisesRegex(ValueError, "command evidence"):
            validate_evidence(self.root, [manual_evidence("manually inspected")], [])
        record = self.check("assert True")
        for field in ("command", "files", "exit_code", "skipped", "mocked_subject", "boundary", "summary"):
            damaged = copy.deepcopy(record)
            del damaged[field]
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_evidence(self.root, [damaged], [])
        record["exit_code"] = False
        with self.assertRaises(ValueError):
            validate_evidence(self.root, [record], [])

    def test_scope_before_execution_and_secret_output(self):
        with self.assertRaisesRegex(ValueError, "workspace"):
            run_check(self.root, ["invalid-program"], ["../outside"])
        record = self.check("print('Authorization: Bearer ghp_syntheticexample123456')")
        self.assertNotIn("syntheticexample", str(record))

    def test_deleted_input_invalidated_on_recreation(self):
        self.subject.unlink()
        check = self.check("from pathlib import Path; assert not Path('subject.txt').exists()")
        validate_evidence(self.root, [check], [])
        self.subject.write_text("back")
        with self.assertRaisesRegex(ValueError, "stale"):
            validate_evidence(self.root, [check], [])
