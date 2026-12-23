"""Compiles and runs inherit_tags_test.cpp with the clang++ on the PATH (or in CXX)."""
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

SOURCE = pathlib.Path(__file__).with_name("inherit_tags_test.cpp")
MSYS = r"C:\devkitPro\msys2\clang64\bin"


def compiler():
    return os.environ.get("CXX") or shutil.which("clang++") or shutil.which("clang++", path=MSYS)


class InheritTags(unittest.TestCase):
    @unittest.skipUnless(compiler(), "no clang++")
    def test_only_a_buffer_with_every_tag_dirty_inherits_nothing(self):
        cxx = compiler()
        env = dict(os.environ, PATH=str(pathlib.Path(cxx).parent) + os.pathsep + os.environ["PATH"])
        with tempfile.TemporaryDirectory() as folder:
            program = pathlib.Path(folder) / "inherit_tags_test.exe"
            build = subprocess.run([cxx, "-std=c++20", "-Wall", "-Werror", str(SOURCE), "-o", str(program)],
                                   capture_output=True, text=True, env=env)
            self.assertEqual(build.returncode, 0, build.stderr)
            run = subprocess.run([str(program)], capture_output=True, text=True, env=env)
            self.assertEqual(run.returncode, 0, run.stdout)


if __name__ == "__main__":
    unittest.main()
