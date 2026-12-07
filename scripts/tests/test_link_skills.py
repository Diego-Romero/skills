"""Exercise installer behavior against real filesystem collisions, never user skill folders."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]

class LinkSkillsTests(unittest.TestCase):
    def invoke(self, destination, *names):
        return subprocess.run(['bash', str(ROOT/'scripts/link-skills.sh'), '--dest', str(destination), *names], capture_output=True, text=True)

    def test_selected_install_and_repeat_are_idempotent(self):
        with tempfile.TemporaryDirectory() as temp:
            dest=Path(temp)/'skills'
            for _ in range(2):
                result=self.invoke(dest,'task-driver','task-retro')
                self.assertEqual(result.returncode,0,result.stderr)
                self.assertEqual((dest/'task-driver').resolve(),ROOT/'task-driver')
            self.assertEqual(sorted(p.name for p in dest.iterdir()),['task-driver','task-retro'])

    def test_directory_collision_preserves_data_and_prevents_partial_install(self):
        with tempfile.TemporaryDirectory() as temp:
            dest=Path(temp)/'skills';existing=dest/'task-retro';existing.mkdir(parents=True)
            (existing/'keep.txt').write_text('owned by user')
            self.assertNotEqual(self.invoke(dest,'task-driver','task-retro').returncode,0)
            self.assertEqual((existing/'keep.txt').read_text(),'owned by user')
            self.assertFalse((dest/'task-driver').exists())

    def test_foreign_symlink_is_preserved(self):
        with tempfile.TemporaryDirectory() as temp:
            dest=Path(temp)/'skills';dest.mkdir();other=Path(temp)/'other';other.mkdir()
            (dest/'task-driver').symlink_to(other,target_is_directory=True)
            self.assertNotEqual(self.invoke(dest,'task-driver').returncode,0)
            self.assertEqual((dest/'task-driver').resolve(),other.resolve())

    def test_destination_inside_source_is_rejected(self):
        dest=ROOT/'factory/work/installer-test-must-not-exist'
        self.assertFalse(dest.exists())
        self.assertNotEqual(self.invoke(dest,'task-driver').returncode,0)
        self.assertFalse(dest.exists())

if __name__=='__main__': unittest.main()
