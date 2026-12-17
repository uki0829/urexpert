import tempfile
import unittest
from pathlib import Path
from demo import build, refine
from workflow import Run

REQUEST = 'Plot orders: North 0, South 15.25'


class Tests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.path = self.folder / 'state.json'

    def test_modules(self):
        guide = Path('AGENTS.md').read_text()
        modules = list(Path('.agents/skills').glob('*/SKILL.md'))
        self.assertGreaterEqual(len(modules), 8)
        for path in modules:
            body = path.read_text()
            self.assertIn(path.parent.name, guide)
            self.assertTrue(body.startswith(f'---\nname: {path.parent.name}\ndescription: '))
            for heading in 'Activation Inputs Procedure Outputs Guardrails Completion'.split():
                self.assertIn('## '+heading+'\n', body)

    def test_graph(self):
        run = Run.create(self.path, refine(REQUEST), {
            'a': dict(action='read'), 'b': dict(action='inspect', priority=2),
            'c': dict(action='merge', needs=['a', 'b'])})
        self.assertEqual(run.ready(), ['b', 'a'])
        with self.assertRaises(ValueError):
            run.done('c', 'premature')
        with self.assertRaises(ValueError):
            run.verify('data', 'premature')
        run.done('b', 'pass')
        run.block('a', 'missing input')
        run = Run(self.path)
        self.assertFalse(run.ready())
        run.invalidate('a', 'input restored')
        run.done('a', 'pass')
        run.done('c', 'merged')
        run.verify('data', 'match')
        self.assertFalse(run.complete)
        run.verify('output', 'match')
        self.assertTrue(Run(self.path).complete)
        run.invalidate('a', 'new request')
        self.assertEqual(list(run.data['completed']), ['b'])
        self.assertFalse(run.data['evidence'])
        self.assertFalse(run.complete)

    def test_parallel_repair_and_revision(self):
        from threading import Barrier
        barrier = Barrier(2)
        tasks = {'a': dict(action='read'), 'b': dict(action='inspect'),
                 'c': dict(action='merge', needs=['a', 'b'])}
        run = Run.create(self.path, refine(REQUEST), tasks)

        def read():
            barrier.wait(timeout=3)
            return 'ok'

        def fail():
            barrier.wait(timeout=3)
            raise ValueError('bad input')

        run.execute({'a': read, 'b': fail}, workers=2)
        self.assertIn('b', run.data['blocked'])
        self.assertEqual(run.data['completed'], {'a': 'ok'})
        run.invalidate('b', 'fixed')
        run.execute({'b': lambda: 'ok', 'c': lambda: 'merged'})
        tasks['b']['action'] = 'new analysis'
        run.revise(refine(REQUEST), tasks, 'changed approach')
        self.assertEqual(run.ready(), ['b'])
        self.assertEqual(run.data['completed'], {'a': 'ok'})

    def test_bad_graph(self):
        for key in ['x', 'missing']:
            with self.assertRaises(ValueError):
                Run.create(self.path, refine(REQUEST), {'x': dict(action='read', needs=[key])})

    def test_invalid_requests(self):
        for prompt in ['what?', 'Chart: A 1', 'Plot: a 3, A 4', 'Plot: A -3, B 0',
                       'Chart: A 1.111, B 2', 'Plot: A 1000000001, B 0']:
            with self.assertRaises(ValueError):
                refine(prompt)

    def test_recovery(self):
        run = build(REQUEST, self.folder)
        self.assertTrue(run.complete)
        output = self.folder / 'index.html'
        output.write_text('broken')
        self.assertTrue(build(REQUEST, self.folder).complete)
        self.assertIn('South', output.read_text())
        with self.assertRaises(ValueError):
            build('Plot: A 3, B 4', self.folder)

    def test_escape(self):
        build('Chart: </script><script> 2, =A1 4', self.folder)
        self.assertNotIn('</script><script>', (self.folder/'index.html').read_text())
