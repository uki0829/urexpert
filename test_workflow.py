import subprocess
import sys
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
        modules = list(Path('skills').glob('*/SKILL.md'))
        self.assertIn(Path('skills/excelsior/SKILL.md'), modules)
        self.assertGreaterEqual(len(modules), 9)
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


class SlashCommands(unittest.TestCase):
    def test_commands(self):
        import subprocess
        import sys
        modules = sorted(Path('skills').glob('*/SKILL.md'))
        for path in modules:
            command = '/' + path.parent.name
            self.assertIn(f'[`{command}`]({path})', Path('README.md').read_text())
            prompt = subprocess.check_output(
                [sys.executable, 'skills', '--preview', command, 'check this'], text=True)
            self.assertIn(path.read_text(), prompt)
            self.assertTrue(prompt.endswith('User request:\ncheck this\n'))
            for other in modules:
                if other != path:
                    self.assertNotIn(other.read_text(), prompt)

    def test_interactive(self):
        import subprocess
        import sys
        output = subprocess.check_output(
            [sys.executable, 'skills', '--preview'], text=True,
            input='/\n/plan first task\n/verify second task\n/exit\n/build ignored\n')
        self.assertIn('/adapt', output)
        self.assertIn('skills/plan/SKILL.md', output)
        self.assertIn('skills/verify/SKILL.md', output)
        self.assertNotIn('ignored', output)

    def test_handoff(self):
        import runpy
        from unittest.mock import patch
        dispatch = runpy.run_path('skills/__main__.py')['dispatch']
        with patch('subprocess.run') as run, patch('sys.stderr'):
            for bad in ['/unknown task', '/../build task', '/plan', '/plan;echo task']:
                self.assertEqual(dispatch(bad, False), 2)
            run.assert_not_called()
            run.return_value.returncode = 7
            self.assertEqual(dispatch('/build echo $(date)', False), 7)
            args, kwargs = run.call_args
            self.assertEqual(args, (['codex', 'exec', '-'],))
            self.assertIn(Path('skills/build/SKILL.md').read_text(), kwargs['input'])
            self.assertIn('echo $(date)', kwargs['input'])


class CodexSkills(unittest.TestCase):
    def test_installed_skills_match_sources(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / 'skills'
            subprocess.run([sys.executable, 'sync_codex.py', '--dest', str(destination)],
                           check=True, capture_output=True)
            sources = list(Path('skills').glob('*/SKILL.md'))
            self.assertEqual({path.parent.name for path in destination.glob('*/SKILL.md')},
                             {f'urexpert-{source.parent.name}' for source in sources})
            for source in sources:
                name = source.parent.name
                installed = destination / f'urexpert-{name}'
                expected = source.read_text(encoding='utf8').replace(
                    f'\nname: {name}\n', f'\nname: urexpert-{name}\n', 1)
                self.assertEqual((installed / 'SKILL.md').read_text(encoding='utf8'), expected)
                metadata = (installed / 'agents' / 'openai.yaml').read_text(encoding='utf8')
                self.assertIn(f'$urexpert-{name}', metadata)
