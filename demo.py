"""Offline example adapter for labeled, nonnegative values."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from workflow import Run

TEMPLATE = Path(__file__).with_name('chart.html')


def refine(request):
    title, sep, pairs = request.partition(':')
    if not sep or not re.search(r'\b(chart|compare|plot|visualize)\b', title, re.I):
        raise ValueError('Try "Chart weekly orders: Mon 12, Tue 18"')
    title = re.sub(r'^.*?\b(chart|compare|plot|visualize)\b\s*(?:of\s+)?', '', title, flags=re.I).strip()
    rows = []
    for pair in pairs.strip().removesuffix('.').split(','):
        match = re.fullmatch(r'(.+?)\s+(\d+(?:\.\d{1,2})?)', pair.strip())
        if not match or float(match[2]) > 1e9:
            raise ValueError('Each item needs a label and a value from 0 to 1 billion (up to two decimals)')
        rows.append([match[1], float(match[2])])
    if len(rows) < 2 or len({k.casefold() for k, v in rows}) != len(rows):
        raise ValueError('Supply at least two distinct labels')
    title = title or 'Comparison'
    return dict(request=request, objective=f'Compare {title} across {len(rows)} categories',
                constraints=['Offline HTML'], dependencies=['chart.html'],
                deliverables=['index.html'], assumptions=['Values share one unit'],
                criteria={'data': 'Preserve labels and values', 'output': 'Embed data in the offline chart'},
                title=title[0].upper()+title[1:], rows=rows)


def build(request, folder):
    spec = refine(request)
    folder = Path(folder)
    checkpoint = folder / 'state.json'
    output = folder / 'index.html'
    tasks = {'render': {'action': 'Render interactive chart'},
             'check': {'action': 'Check embedded values', 'needs': ['render']}}
    run = Run(checkpoint) if checkpoint.exists() else Run.create(checkpoint, spec, tasks)
    if run.data['spec'] != spec:
        raise ValueError('Use a new output folder for a changed request')
    payload = json.dumps([spec['title'], spec['rows']]).replace('<', r'\u003c')
    html = TEMPLATE.read_text(encoding='utf8').replace('@@DATA@@', payload)
    digest = hashlib.sha256(html.encode()).hexdigest()
    if 'render' in run.data['completed'] and (
            not output.exists() or output.read_bytes() != html.encode()):
        run.invalidate('render', 'Output missing or changed')
    if 'render' in run.ready():
        output.write_bytes(html.encode())
        run.done('render', digest)
    actual = output.read_text(encoding='utf8')
    embedded = actual.partition('type="application/json">')[2].partition('</script>')[0]
    if json.loads(embedded) != [spec['title'], spec['rows']] or actual != html:
        run.invalidate('render', 'Round trip failed')
        raise ValueError('Output verification failed')
    if 'check' in run.ready():
        run.done('check', 'Read back index.html')
    run.verify('data', f'{len(spec["rows"])} labeled values matched after JSON round trip')
    run.verify('output', f'index.html matched rendered template, SHA256 {digest}')
    return run


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('request')
    parser.add_argument('--out', default='.runs/demo')
    args = parser.parse_args()
    try:
        result = build(args.request, args.out)
        print(result.data['spec']['objective'], Path(args.out) / 'index.html')
    except ValueError as error:
        parser.error(str(error))
