"""Anki-independent tests of original tagger functions using AST-selected logic.

The UI and hook imports require aqt, so extract only pure data functions for tests.
The source file remains the source of truth: no duplicate implementation here.
"""
import ast
import re
import unittest
from html import unescape
from pathlib import Path
from types import SimpleNamespace

SOURCE = Path(__file__).resolve().parents[1] / '__init__.py'
tree = ast.parse(SOURCE.read_text(encoding='utf-8'))
selected = [node for node in tree.body if (
    isinstance(node, ast.Assign) and any(
        isinstance(t, ast.Name) and t.id == 'KANJI_PATTERN' for t in node.targets
    )) or (isinstance(node, ast.FunctionDef) and node.name in {
        '_plain_text', '_analyze_kanji', '_tag_notes'
    })]
namespace = {'re': re, 'unescape': unescape}
exec(compile(ast.Module(body=selected, type_ignores=[]), str(SOURCE), 'exec'), namespace)

class FakeNote(dict):
    def __init__(self, nid, **fields):
        super().__init__(**fields)
        self.id = nid

class FakeCol:
    def __init__(self):
        self.notes = {
            10: FakeNote(10, Expression='日本語'),
            11: FakeNote(11, Expression='仮名'),
            20: FakeNote(20, Kanji='日', Components='一'),
            21: FakeNote(21, Kanji='一', Components=''),
            22: FakeNote(22, Kanji='日月', Components=''),
        }
        self.cards = {100: 10, 101:10, 102:11, 200:20, 201:21, 202:22}
        self.ops=[]
        self.tags=SimpleNamespace(bulk_add=lambda ids, name: self.ops.append((name, list(ids))))

    def find_cards(self, query):
        return [100,101,102] if 'is:review' in query else [200,201,202]

    def get_card(self, cid):
        return SimpleNamespace(nid=self.cards[cid])

    def get_note(self, nid):
        return self.notes[nid]

    def add_custom_undo_entry(self, description):
        self.ops.append(('begin', description))
        return 5

    def merge_undo_entries(self, undo_id):
        self.ops.append(('merge', undo_id))
        return 'merged'

class TaggerTests(unittest.TestCase):
    def setUp(self):
        self.col=FakeCol()
        self.settings=dict(vocab_deck='Vocab',kanji_deck='Kanji',vocab_field='Expression',kanji_field='Kanji',components_field='Components')

    def test_dedup_components_exact_field(self):
        result=namespace['_analyze_kanji'](self.col,self.settings)
        self.assertEqual(result['vocab_ids'], [10,11])
        self.assertEqual(result['kanji_ids'], [20,21])
        self.assertNotIn(22,result['kanji_ids']) # multi-character kanji field not exact

    def test_tag_only_undoable(self):
        result=namespace['_analyze_kanji'](self.col,self.settings)
        out=namespace['_tag_notes'](self.col,result)
        self.assertEqual(out,'merged')
        self.assertIn(('kanjisearched', [10,11]),self.col.ops)
        self.assertIn(('kanjitagged', [20,21]),self.col.ops)
        self.assertEqual(self.col.ops[-1],('merge',5))

    def test_optional_components(self):
        self.settings['components_field']='-'
        result=namespace['_analyze_kanji'](self.col,self.settings)
        self.assertEqual(result['kanji_ids'], [20])

if __name__ == '__main__': unittest.main()
