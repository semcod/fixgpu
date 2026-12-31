import unittest,math
from unittest.mock import patch
from fixgpu.api import memory_fraction,number,observation,review
class ApiTests(unittest.TestCase):
 def test_invalid(self):
  for x in [None,True,float('nan'),float('inf'),-1]:self.assertIsNone(number(x))
 def test_vram(self):
  self.assertEqual(memory_fraction(90,100),.9)
  self.assertIsNone(memory_fraction(110,100))
  self.assertIsNone(memory_fraction(0,0))
 @patch('fixgpu.api.sysfs',return_value={'status':'UNKNOWN','devices':[]})
 @patch('fixgpu.api.nvidia',return_value={'status':'UNKNOWN','devices':[]})
 def test_unknown(self,*m):
  r=observation();self.assertFalse(r['authority']);self.assertEqual(review(r)['findings'][0]['classification'],'UNKNOWN')
 def test_pressure_not_cause(self):
  r=review({'devices':[{'source':'nvidia-smi','local_id':'0','vram_total_bytes':100,'vram_used_bytes':91,'busy_percent':95}]})
  self.assertEqual(len(r['findings']),2);self.assertTrue(all(x['classification']=='SIGNAL_NOT_CAUSE' for x in r['findings']));self.assertFalse(r['authority'])
 @patch('fixgpu.api.sysfs',return_value={'status':'OBSERVED','devices':[{'card':'card1','pci_address':'0000:01:00.0','vendor':'0x10de','device':'0x2882','mem_info_vram_total':None,'mem_info_vram_used':None,'gpu_busy_percent':None}]})
 @patch('fixgpu.__main__.subprocess.run')
 @patch('fixgpu.__main__.shutil.which',return_value='/usr/bin/nvidia-smi')
 def test_overlapping_rows_share_pci_address(self,which,run,drm):
  run.return_value.returncode=0;run.return_value.stdout='0, 00000000:01:00.0, NVIDIA RTX, 580.0, 8192, 1024, 25, 10, 55, [N/A]'
  a,b=observation()['devices']
  self.assertEqual(a['local_id'],'0');self.assertEqual(a['pci_address'],b['pci_address']);self.assertIsNone(a['power_w'])
