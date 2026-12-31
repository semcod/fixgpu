import unittest
from unittest.mock import patch
from fixgpu.__main__ import nvidia,parse_rows,pci_address
class Tests(unittest.TestCase):
 def test_valid(self):
  r=parse_rows('0, 00000000:01:00.0, NVIDIA RTX, 580.0, 8192, 1024, 25, 10, 55, 40.1')[0]
  self.assertEqual(r['memory.used'],1024);self.assertEqual(r['power.draw'],40.1)
 def test_unsupported(self):
  self.assertIsNone(parse_rows('0, 00000000:01:00.0, NVIDIA RTX, 580.0, 8192, 1024, N/A, N/A, N/A, N/A')[0]['power.draw'])
 def test_bad_rows(self):
  with self.assertRaises(ValueError):parse_rows('0,wrong')
 @patch('fixgpu.__main__.shutil.which',return_value=None)
 def test_absence(self,m):self.assertEqual(nvidia()['status'],'UNKNOWN_TOOL_UNAVAILABLE')
 def test_index_stays_text(self):
  self.assertEqual(parse_rows('0, 00000000:01:00.0, NVIDIA RTX, 580.0, 8192, 1024, 25, 10, 55, 40.1')[0]['index'],'0')
 def test_pci_address(self):
  self.assertEqual(pci_address('00000000:0A:00.0'),'0000:0a:00.0')
  self.assertEqual(pci_address('0000:0a:00.0'),'0000:0a:00.0')
  for x in ['','[N/A]','simple-framebuffer']:self.assertIsNone(pci_address(x))
if __name__=='__main__':unittest.main()
