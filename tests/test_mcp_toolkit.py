from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import unittest
from mcp_toolkit import calculator_registry
class TestMcp(unittest.TestCase):
    def test_call(self): self.assertEqual(calculator_registry().call("add",{"a":2,"b":3})["result"],5)
    def test_validation(self): self.assertFalse(calculator_registry().call("add",{"a":"2","b":3})["ok"])
    def test_unknown(self): self.assertEqual(calculator_registry().call("missing",{})["error"],"unknown_tool")
if __name__=="__main__": unittest.main()
