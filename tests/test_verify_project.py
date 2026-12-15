import hashlib
import unittest

from tools.verify_project import verify_hashes, verify_skill


class PublicationGuards(unittest.TestCase):
    def test_exact_hashes_accepted(self):
        verify_hashes({"source.py": b"original"}, {"source.py": hashlib.sha256(b"original").hexdigest()})

    def test_changed_hash_refused(self):
        with self.assertRaises(ValueError):
            verify_hashes({"source.py": b"changed"}, {"source.py": hashlib.sha256(b"original").hexdigest()})

    def test_unpublished_hash_bound_file_refused(self):
        with self.assertRaises(ValueError):
            verify_hashes({}, {"source.py": "0" * 64})

    def test_skill_with_body_accepted(self):
        verify_skill(b"---\nname: Agent Conclave\ndescription: Scope-bound coordination.\n---\n# Instructions\n")

    def test_missing_frontmatter_refused(self):
        with self.assertRaises(ValueError):
            verify_skill(b"# Instructions\n")

    def test_missing_name_refused(self):
        with self.assertRaises(ValueError):
            verify_skill(b"---\ndescription: Only description.\n---\nInstructions\n")

    def test_missing_description_refused(self):
        with self.assertRaises(ValueError):
            verify_skill(b"---\nname: Agent Conclave\n---\nInstructions\n")

    def test_empty_body_refused(self):
        with self.assertRaises(ValueError):
            verify_skill(b"---\nname: Agent Conclave\ndescription: Coordination.\n---\n \n")


if __name__ == "__main__":
    unittest.main()
