"""Check concise English notebook source and preserved scientific validators."""
import ast
import io
import json
from pathlib import Path
import re
import tokenize


ROOT = Path(__file__).resolve().parents[1]
VIETNAMESE = re.compile('[À-ÖØ-öø-ÿĐđẠ-ỹ]')


class IgnoreText(ast.NodeTransformer):
    def visit_Constant(self, node):
        if isinstance(node.value, str):
            return ast.copy_location(ast.Constant(value='<presentation text>'), node)
        return node


def main():
    records = []
    for path in (ROOT / 'notebooks').glob('*.ipynb'):
        notebook = json.loads(path.read_text(encoding='utf-8'))
        code_cells = 0
        for cell in notebook['cells']:
            source = ''.join(cell['source'])
            assert not VIETNAMESE.search(source), (path, 'Vietnamese source text remains')
            assert ';' not in source, (path, 'A source semicolon remains')
            if cell['cell_type'] == 'code':
                comments = [token for token in tokenize.generate_tokens(io.StringIO(source).readline)
                            if token.type == tokenize.COMMENT]
                assert len(comments) == 1 and comments[0].start[0] == 1, (path, 'Unexpected cell comments')
                code_cells += 1
        record = {'notebook': path.name, 'code_cells': code_cells, 'presentation': 'verified'}
        if path.name[:2] in {'03', '04'}:
            backup = ROOT / 'results/colab/submitted_notebooks/20261210' / path.name
            original = json.loads(backup.read_text(encoding='utf-8'))
            images = 0
            for old, new in zip(original['cells'], notebook['cells']):
                if 'validation' in old.get('metadata', {}).get('tags', []):
                    before = IgnoreText().visit(ast.parse(''.join(old['source'])))
                    after = IgnoreText().visit(ast.parse(''.join(new['source'])))
                    assert ast.dump(before) == ast.dump(after), (path, 'Scientific validator changed')
                images += sum(key.startswith('image/') for output in old.get('outputs', [])
                              for key in output.get('data', {}))
            record.update(scientific_validator='unchanged', original_colab_images=images,
                          original_execution=str(backup.relative_to(ROOT)),
                          active_execution='archive review, see notebook_execution_validation.json')
        records.append(record)
    destination = ROOT / 'results/colab/presentation_validation.json'
    destination.write_text(json.dumps(records, indent=2) + '\n')
    print(json.dumps(records, indent=2))


if __name__ == '__main__':
    main()
