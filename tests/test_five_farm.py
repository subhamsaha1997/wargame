import unittest
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'simulation' / 'historical'))
import numpy as np
from scipy.optimize import minimize
from five_farm import (K, exact_program, exports, evaluate, maximum_fine, weights,
                       calculate, figure_blocks, write_figure_blocks)


class FiveFarmTests(unittest.TestCase):
    def test_independent_optimization(self):
        rng = np.random.default_rng(427)
        for _ in range(8):
            q = rng.uniform(10, 80, 8)
            s = rng.uniform(70, 180, 8)
            p = rng.uniform(-30, 100, 8)
            c, _ = weights(q, s, p)
            base = exports(q, q, s)
            gain = lambda u: float(p @ (exports(q+u, q, s)-base))
            for ball in (False, True):
                kwargs = {'radius': 8.} if ball else {'w':c, 'budget':5*np.linalg.norm(c)}
                u, value, dual = exact_program(q, s, p, 20., **kwargs)
                constraint = (lambda u:64-u@u) if ball else (lambda u:kwargs['budget']-c@u)
                self.assertGreaterEqual(constraint(u), -1e-7)
                self.assertAlmostEqual(value, dual, places=6)
                result = minimize(lambda x:-gain(x), u, method='SLSQP', bounds=[(0,20)]*len(q),
                                  constraints=[{'type':'ineq','fun':constraint}], options={'ftol':1e-9,'maxiter':200})
                self.assertAlmostEqual(value, -result.fun, places=5)

    def test_neutral_and_disabled(self):
        q = np.full(24, 20.)
        s = np.full(24, 145.)
        p = np.full(24, 50.)
        p[-4:] = -20
        s[-4:] = 100
        row = evaluate(q,s,p,q,20.,5.,4.741951364563077)
        self.assertAlmostEqual(row['shift'],8.)
        self.assertAlmostEqual(row['aligned'],row['proxy'])
        self.assertLessEqual(row['union_lower'],row['union_upper']+1e-8)
        self.assertAlmostEqual(row['kappa_lower'],row['kappa_upper'])
        zero = np.zeros(24)
        row = evaluate(zero,s,p,zero,20.,5.,4.741951364563077)
        self.assertEqual(row['aligned'],0.)
        self.assertEqual(row['omnibus'],0.)
        self.assertEqual(row['fixed_fine_upper'],0.)

    def test_figure_blocks_distinguish_tail_status(self):
        days = ['2025-04-11','2025-04-12','2025-04-13']
        data = np.zeros((3,5,24,3))
        data[...,0] = 40
        data[...,1] = 40
        data[...,2] = 40
        data[1,:,12:,0] = 20
        data[1,:,12:,1] = 20
        data[1,:,12:,2] = -20
        data[2,...,2] = -20
        data[2,...,1] = 0
        rows = calculate(days,data)
        example,op,heat,farm,precision,mask = figure_blocks(days,data,rows)
        self.assertEqual(example,'2025-04-12')
        self.assertEqual(op.shape,(24,4))
        self.assertEqual(np.array(heat).shape,(5,24,3))
        self.assertEqual(np.array(farm).shape,(5,9))
        self.assertEqual(np.array(precision).shape,(2,6))
        self.assertEqual(mask[0][-3:],[0,5,0])
        self.assertEqual(mask[1][-3:],[5,0,0])
        self.assertEqual(mask[2][-3:],[0,0,5])
        self.assertTrue(np.isnan(mask[0][1]))
        self.assertGreater(mask[1][1],3.)
        f = io.StringIO()
        f.write('# block 1: old\n1 2\n')
        write_figure_blocks(f,days,data,rows)
        blocks = f.getvalue().split('\n\n\n')
        self.assertEqual(len(blocks),6)
        self.assertEqual(len(blocks[2].split('\n\n')),5)

    def test_fine(self):
        value, binding = maximum_fine(.025,6.)
        self.assertAlmostEqual(value,6.43259093182,places=8)
        self.assertAlmostEqual(binding,.484966074,places=6)
        value, binding = maximum_fine(.025,.1)
        self.assertEqual(binding,.1)


if __name__ == '__main__':
    unittest.main()
