"""Fallback text remains complete while embedded original bytes stay untouched."""
import base64
import html
import json
from pathlib import Path
import re
import tempfile
import unittest
from build_report_html import build
from deliver_report import verify


class FallbackTests(unittest.TestCase):
    def test_windows_source_and_literal_template_text_roundtrip(self):
        raw = b'\xef\xbb\xbf' + '# 虚构标题\r\n\r\n## 内容\r\n原文 @@TITLE@@ </script> & 末尾保留。\r\n'.encode('utf-8')
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder)/'FM-2030-001-2030-05-17.md'
            source.write_bytes(raw)
            output = build(source)
            page = output.read_text(encoding='utf-8')
            fallback = re.search(r'id="static-fallback"[^>]*><pre>(.*?)</pre>',page,re.S)[1]
            self.assertEqual(html.unescape(fallback),raw.decode('utf-8-sig').replace('\r\n','\n'))
            settings=json.loads(re.search(r'id="report-settings" type="application/json">(.*?)</script>',page,re.S)[1])
            self.assertEqual(base64.b64decode(settings['markdownBase64']),raw)
            self.assertEqual(settings['title'],'虚构标题')
            self.assertEqual(source.read_bytes(),raw)
            self.assertEqual(verify(source,output)['embedded_markdown'],'exact')


if __name__ == '__main__':
    unittest.main()
