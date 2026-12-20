import itertools
import json
import unittest
from pathlib import Path
from experiment import tasks, instance, METHODS
from skills.discovery.scripts.frontier import search, area, pareto, solve


class Frontier(unittest.TestCase):
    def test_area_independent_grid(self):
        points = list(itertools.product(range(3), repeat=2))
        for mask in range(512):
            group = [p for i,p in enumerate(points) if mask & (1 << i)]
            expected = {(a,b) for x,y in group for a in range(x) for b in range(y)}
            self.assertEqual(area(group + group), len(expected))

    def test_dominance(self):
        self.assertEqual(list(pareto([(3,1),(3,2),(1,3),(2,2),(3,2)])), [(3,2),(1,3)])

    def test_replay(self):
        for method in (*METHODS, 'swap'):
            calls = []
            def evaluator(mask):
                calls.append(mask)
                return instance('projects', 5)(mask)
            a = search(evaluator, 12, 64, 5, method)
            self.assertEqual(len(calls), 64)
            self.assertEqual(a, search(evaluator, 12, 64, 5, method))
            self.assertTrue(all(0 <= m < 4096 for m, _ in a))

    def test_exhausted(self):
        trace = search(lambda m: None if m else (0,0), 1, 10, method='swap')
        self.assertEqual(len(trace), 10)

    def test_malformed(self):
        for result in (None, (1,), (-1,2), (float('nan'),2)):
            with self.assertRaises(ValueError):
                search(lambda _: result, 2, 4)
        with self.assertRaises(ValueError):
            solve(dict(items=[[True,0,1]], budget=1))

    def test_cli_fixture(self):
        spec = json.loads(Path('demo/projects.json').read_text())
        result = solve(spec)
        self.assertEqual(result['unique'], 64)
        for option in result['frontier']:
            cost,x,y = map(sum, zip(*(spec['items'][i] for i in option['indices'])))
            self.assertLessEqual(cost, spec['budget'])
            self.assertEqual((x,y), option['objectives'])

    def test_parser(self):
        self.assertEqual(len(dict(tasks())), 6)
        self.assertEqual(dict(tasks())['A']['BCH'], (27,11))
