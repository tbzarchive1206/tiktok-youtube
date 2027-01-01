import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from openpyxl import Workbook
import update_tiktok_data as sync

class ImportTests(unittest.TestCase):
 def workbook(self, header='Członkowie THE BOYZ'):
  wb=Workbook();ws=wb.active
  ws.append(['Data (YYMMDD)',header,'Link TikTok'])
  ws.append(['190106','Hyunjae, Hwall','https://www.tiktok.com/@istent_theboyz/video/6643290671404813570'])
  ws.append(['260101','Sangyeon','https://www.tiktok.com/@officl_theboyz/video/7000000000000000001'])
  ws.append(['260102','Sangyeon','https://www.tiktok.com/@leesangyeon_hq/video/7000000000000000002'])
  b=io.BytesIO();wb.save(b);return b.getvalue()
 def test_column_import_and_date(self):
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'data.js'
   with patch.object(sync,'OUT',out), patch.object(sync.urllib.request,'urlopen',return_value=io.BytesIO(self.workbook())):
    sync.main()
   videos=json.loads(out.read_text(encoding='utf-8').split('=',1)[1].strip().removesuffix(';'))['videos']
   video=next(item for item in videos if item['tiktokId']=='6643290671404813570')
   self.assertEqual(video['members'],['Hyunjae','Hwall'])
   self.assertEqual(video['date'],'2019-01-06')
 def test_new_accounts_are_imported(self):
  wb=Workbook();ws=wb.active
  ws.append(['Data (YYMMDD)','Członkowie THE BOYZ','Link TikTok'])
  ws.append(['270101','Sangyeon','https://www.tiktok.com/@officl_theboyz/video/7000000000000000001'])
  ws.append(['270102','Sangyeon','https://www.tiktok.com/@leesangyeon_hq/video/7000000000000000002'])
  b=io.BytesIO();wb.save(b)
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'data.js'
   with patch.object(sync,'OUT',out), patch.object(sync.urllib.request,'urlopen',return_value=io.BytesIO(b.getvalue())):
    sync.main()
   videos=json.loads(out.read_text(encoding='utf-8').split('=',1)[1].strip().removesuffix(';'))['videos']
   self.assertEqual({video['account'] for video in videos},{'officl_theboyz','leesangyeon_hq'})
 def test_official_instagram_post_uses_youtube_id(self):
  wb=Workbook();ws=wb.active
  ws.append(['DATA (YYMMDD','Członkowie THE BOYZ','Link TikTok','Link Youtube'])
  ws.append(['260101','Sangyeon','https://www.instagram.com/reel/CGGOHDXhhK-/','https://youtube.com/embed/AbCdEfGhIjK'])
  ws.append(['260102','Sangyeon','https://www.tiktok.com/@leesangyeon_hq/video/7000000000000000002','https://youtu.be/QwErTyUiOp1'])
  b=io.BytesIO();wb.save(b)
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'data.js'
   with patch.object(sync,'OUT',out), patch.object(sync.urllib.request,'urlopen',return_value=io.BytesIO(b.getvalue())):
    sync.main()
   videos=json.loads(out.read_text(encoding='utf-8').split('=',1)[1].strip().removesuffix(';'))['videos']
   video=next(item for item in videos if item['account']=='officl_theboyz')
   self.assertEqual(video['account'],'officl_theboyz')
   self.assertEqual(video['tiktokId'],'AbCdEfGhIjK')
   self.assertEqual(video['youtubeUrl'],'https://youtube.com/shorts/AbCdEfGhIjK')
   self.assertEqual(video['date'],'2026-01-01')
   self.assertEqual(video['dateCode'],'260101')
 def test_missing_column_preserves_data(self):
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'data.js';out.write_text('original')
   with patch.object(sync,'OUT',out), patch.object(sync.urllib.request,'urlopen',return_value=io.BytesIO(self.workbook('Other'))):
    with self.assertRaisesRegex(RuntimeError,'Missing'):
     sync.main()
   self.assertEqual(out.read_text(),'original')

if __name__=='__main__':unittest.main()
