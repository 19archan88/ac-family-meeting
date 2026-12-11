"""Meaningful regression: quoted labels must not become suggested dialogue."""
import unittest
from handbook_layout import split_speech

class HandbookSpeechTests(unittest.TestCase):
    def test_quoted_status_stays_in_explanation(self):
        body='没答应的事，下次不检查成“没有完成”。'
        self.assertEqual(split_speech(body),(body,''))

    def test_only_explicit_final_utterance_becomes_bubble(self):
        body='有人沉默，不代表同意。\n“先跳过我。” “我需要停一下。”'
        self.assertEqual(split_speech(body),('有人沉默，不代表同意。','“先跳过我。” “我需要停一下。”'))

if __name__=='__main__':unittest.main()
