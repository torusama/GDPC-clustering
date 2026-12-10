"""One selection registry for report generation, validation and notebook viewing."""
import json
from pathlib import Path, PureWindowsPath

from src.config import PROJECT_ROOT


def selection(root=PROJECT_ROOT):
    """Read repository-relative evidence paths without allowing escaped paths."""
    root = Path(root)
    result = json.loads((root / 'configs/report_evidence.json').read_text(encoding='utf-8'))
    if set(result['selected']) != {'01', '02', '03', '04', 'inputs', 'machine'}:
        raise ValueError('Evidence registry must define all experiments, inputs and Machine')
    extra_paths = list(result.get('input_directories', {}).values()) + list(result.get('colab_jobs', {}).values())
    if result.get('author_comparison'):
        extra_paths.append(result['author_comparison'])
    for value in list(result['selected'].values()) + extra_paths + ([result['colab_batch']] if result.get('colab_batch') else []):
        path = Path(value)
        if path.is_absolute() or PureWindowsPath(value).drive or '..' in path.parts:
            raise ValueError('Evidence path must stay inside the repository')
        if not (root / path).resolve().is_relative_to(root.resolve()):
            raise ValueError('Evidence path resolves outside the repository')
    return result
