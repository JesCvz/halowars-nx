"""The generated code gives 0 for 2^x far below zero, as the console does.

Compiles and runs vexptefp_range_test.cpp with the clang++ on the PATH (or in CXX).
"""
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

SOURCE = pathlib.Path(__file__).with_name("vexptefp_range_test.cpp")
PORT = pathlib.Path(__file__).resolve().parents[2]
TABLES = PORT / "sdk/src/core/ppc_estimates.cpp"
INCLUDES = [f"-I{PORT / 'sdk/include'}", f"-I{PORT / 'sdk/thirdparty/simde'}", f"-I{PORT / 'sdk/thirdparty/fmt/include'}"]
MSYS = r"C:\devkitPro\msys2\clang64\bin"


def compiler():
    return os.environ.get("CXX") or shutil.which("clang++") or shutil.which("clang++", path=MSYS)


class VexptefpRange(unittest.TestCase):
    def test_the_generator_is_told_to(self):
        lines = (PORT / "app/renut_config.toml").read_text(encoding="utf-8").splitlines()
        self.assertIn("vmx_expte_range = true", [line.strip() for line in lines])

    @unittest.skipUnless(compiler(), "no clang++")
    def test_against_the_console_table(self):
        cxx = compiler()
        env = dict(os.environ, PATH=str(pathlib.Path(cxx).parent) + os.pathsep + os.environ["PATH"])
        with tempfile.TemporaryDirectory() as folder:
            program = pathlib.Path(folder) / "vexptefp_range_test.exe"
            build = subprocess.run([cxx, "-std=c++23", "-O1", *INCLUDES, str(SOURCE), str(TABLES), "-o", str(program)],
                                   capture_output=True, text=True, env=env)
            self.assertEqual(build.returncode, 0, build.stderr)
            run = subprocess.run([str(program)], capture_output=True, text=True, env=env)
            self.assertEqual(run.returncode, 0, run.stdout)


if __name__ == "__main__":
    unittest.main()
