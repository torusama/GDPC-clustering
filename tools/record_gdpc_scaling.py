"""Record the measured implementation's distance-operation counts, without timing claims."""
import json
from pathlib import Path
import numpy as np
import src.gdpc as module


def main():
    original = module.cdist
    rows = []
    for count in (20, 40, 80):
        pairs = [0]
        def measured(first, second):
            pairs[0] += len(first) * len(second)
            return original(first, second)
        module.cdist = measured
        try:
            model = module.GDPC(1.0).fit(np.repeat((np.arange(count // 2) * 10.)[:, None], 2, axis=0))
        finally:
            module.cdist = original
        groups = count // 2
        expected = groups * (groups - 1) * (groups + 1) // 3
        assert pairs[0] == expected
        assert len(set(model.result_.labels)) == groups
        rows.append(dict(n_samples=count, groups=groups, core_distance_pairs=pairs[0], expected_pairs=expected))
    receipt = dict(scope='operation counts only, not a runtime benchmark', rows=rows,
                   finding='Cubic worst-case repeated core-distance work in the preserved measured source.')
    destination = Path('results/colab/gdpc_complexity_probe.json')
    destination.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
