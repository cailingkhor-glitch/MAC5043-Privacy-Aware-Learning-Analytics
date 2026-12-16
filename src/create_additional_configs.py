"""Create the 14 additional MAC5043 experiment configs from existing templates."""
import json
from pathlib import Path


def main():
    configs = Path('configs')
    originals = {f'E{i:02d}': json.loads((configs / f'E{i:02d}.json').read_text(encoding='utf-8-sig')) for i in range(1, 22)}
    planned = []
    for group, template in enumerate(('E01', 'E04', 'E07', 'E10', 'E13', 'E16', 'E19')):
        for offset, seed in enumerate((45, 46)):
            run_id = f'E{22 + 2 * group + offset:02d}'
            data = dict(originals[template], run_id=run_id, seed=seed, status='Planned')
            path = configs / f'{run_id}.json'
            if path.exists() and json.loads(path.read_text(encoding='utf-8-sig')) != data:
                raise SystemExit(f'Refusing to overwrite different existing file: {path}')
            planned.append((path, data))
    for path, data in planned:
        if not path.exists():
            with path.open('x', encoding='utf-8', newline='\n') as f:
                json.dump(data, f, indent=2)
                f.write('\n')
        print(f'{data["run_id"]} | {data["model"]} | seed={data["seed"]} | {data["status"]}')
    print('Additional configurations verified: 14/14')
    print('Total experiment configurations: 35')
    print('Original configuration files and results untouched.')
    print('No training performed.')


if __name__ == '__main__':
    main()
