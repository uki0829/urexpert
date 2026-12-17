"""Single-writer checkpoint store. The host agent supplies decisions and evidence."""
import json
from copy import deepcopy
import os
import tempfile
from pathlib import Path
from graphlib import TopologicalSorter


def validate(spec, tasks):
    for key in ('request', 'objective', 'deliverables', 'criteria'):
        if not spec.get(key):
            raise ValueError(f'Missing {key}')
    if not isinstance(spec['criteria'], dict) or not tasks:
        raise ValueError('Expected criteria and task maps')
    graph = {key: task.get('needs', []) for key, task in tasks.items()}
    for key, needs in graph.items():
        if not tasks[key].get('action') or not isinstance(needs, list) or set(needs) - tasks.keys():
            raise ValueError(f'Invalid task or prerequisites for {key}')
    tuple(TopologicalSorter(graph).static_order())


class Run:
    def __init__(self, path):
        self.path = Path(path)
        self.data = json.loads(self.path.read_text(encoding='utf8'))
        if self.data['version'] != 1:
            raise ValueError('Unknown checkpoint version')
        validate(self.data['spec'], self.data['tasks'])

    @classmethod
    def create(cls, path, spec, tasks):
        validate(spec, tasks)
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        state = dict(version=1, spec=spec, tasks=tasks, completed={}, blocked={},
                     evidence={}, decisions=[])
        with path.open('x', encoding='utf8') as f:
            json.dump(state, f, indent=2)
        return cls(path)

    def save(self):
        with tempfile.NamedTemporaryFile(dir=self.path.parent, mode='w',
                                         encoding='utf8', delete=False) as f:
            json.dump(self.data, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(f.name, self.path)

    def ready(self):
        d = self.data
        return sorted((k for k, t in d['tasks'].items()
                       if k not in d['completed'] and k not in d['blocked']
                       and set(t.get('needs', [])) <= d['completed'].keys()),
                      key=lambda k: -d['tasks'][k].get('priority', 0))

    def execute(self, handlers, workers=1):
        """Handlers are caller-approved zero-argument functions returning result text."""
        from concurrent.futures import ThreadPoolExecutor, as_completed

        with ThreadPoolExecutor(max_workers=workers) as pool:
            while batch := self.ready()[:workers]:
                if set(batch) - handlers.keys():
                    raise ValueError("Missing handler for ready work")
                futures = {pool.submit(handlers[key]): key for key in batch}
                for future in as_completed(futures):
                    key = futures[future]
                    try:
                        result = future.result()
                        if not isinstance(result, str) or not result.strip():
                            raise ValueError('Missing result')
                    except Exception as error:
                        self.block(key, f'{type(error).__name__} in {key}. Inspect handler before retry.')
                    else:
                        self.done(key, result)

    def revise(self, spec, tasks, reason):
        """Keep unchanged branches. Explicitly invalidate semantic input changes."""
        validate(spec, tasks)
        d = self.data
        for key, task in list(d['tasks'].items()):
            if task != tasks.get(key):
                self.invalidate(key, reason)
        d.update(spec=deepcopy(spec), tasks=deepcopy(tasks), evidence={})
        d['decisions'].append(reason)
        self.save()

    def done(self, key, result):
        if key not in self.ready() or not result.strip():
            raise ValueError('Task must be ready and have a result')
        self.data['completed'][key] = result
        self.save()

    def invalidate(self, key, reason):
        d = self.data
        if key not in d['tasks'] or not reason.strip():
            raise ValueError('Expected a known task and a reason')
        affected = {key}
        while True:
            more = {k for k, t in d['tasks'].items() if affected.intersection(t.get('needs', []))}
            if more <= affected:
                break
            affected.update(more)
        for k in affected:
            d['completed'].pop(k, None)
            d['blocked'].pop(k, None)
        d['evidence'].clear()
        d['decisions'].append(f'Reopen {key}: {reason}')
        self.save()

    def block(self, key, reason):
        self.invalidate(key, reason)
        self.data['blocked'][key] = reason
        self.save()

    def verify(self, criterion, observation):
        d = self.data
        if (criterion not in d['spec']['criteria'] or not observation.strip()
                or d['tasks'].keys() != d['completed'].keys() or d['blocked']):
            raise ValueError('Finish work and supply evidence for a known criterion')
        d['evidence'][criterion] = observation
        self.save()

    @property
    def complete(self):
        d = self.data
        return (not d['blocked'] and d['tasks'].keys() == d['completed'].keys()
                and d['spec']['criteria'].keys() == d['evidence'].keys())


if __name__ == '__main__':
    import sys
    run = Run(sys.argv[1])
    print(json.dumps(dict(run.data, ready=run.ready(), complete=run.complete), indent=2))
