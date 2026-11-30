"""Metamorphic and adversarial checks for conservative mechanism retrieval."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from dgp_mechanisms import analyze, compare_mechanisms


def proposal(equations, roles='X baseline, A treatment, Y outcome.', **fields):
    return {'equations': equations, 'fields': {'Variables and causal structure': roles, **fields}}


def scalar(result, key='OUTCOME'):
    return next(c for c in result['components'] if c['name'] == 'Scalar equation: ' + key)


class MechanismTests(unittest.TestCase):
    def test_auxiliary_and_declared_alias_rewrite(self):
        a = proposal('b(x)=1+x; h(x)=2x; Y=b(X)+A h(X)+epsilon', roles='X baseline, A treatment, Y outcome, epsilon noise.')
        b = proposal('Y=1+X+2TX+eta', roles='X baseline, T treatment, Y outcome, eta noise.')
        result = compare_mechanisms(a, b)
        self.assertTrue(result['candidate'])
        self.assertEqual(scalar(result)['status'], 'match')
        self.assertTrue(any(c['status'] == 'unknown' and 'joint' in c['name'] for c in result['components']))

    def test_formatting_fraction_expansion_and_order(self):
        base = proposal('Y=(X+1)^2+A X/2+epsilon')
        for rewritten in (r'Y = X^{2} + 2 X + 1 + \frac{1}{2} A X + epsilon',
                          r'Y = epsilon + A * X * 0.5 + 1 + X^2 + X + X'):
            self.assertEqual(scalar(compare_mechanisms(base, proposal(rewritten)))['status'], 'match')

    def test_parameter_table_binding_preserves_values(self):
        a = proposal('Y=c A X+epsilon', **{'Structural equations': '| c | Effect scale | c=2 |'})
        b = proposal('Y=2 A X+epsilon')
        self.assertEqual(scalar(compare_mechanisms(a, b))['status'], 'match')
        c = proposal('Y=3 A X+epsilon')
        result = compare_mechanisms(a, c)
        self.assertTrue(result['candidate'])
        self.assertEqual(scalar(result)['status'], 'different')
        self.assertIn('coefficient values differ', ' '.join(result['evidence']))
        self.assertEqual(analyze(a)['parameters'], {'c': '2'})

    def test_noise_and_distribution_differences_remain_visible(self):
        a = proposal(r'Y=A X+epsilon; epsilon \sim N(0,1)', roles='X baseline, A treatment, Y outcome, epsilon noise.')
        b = proposal(r'Y=A X+eta; eta \sim Uniform(-1,1)', roles='X baseline, A treatment, Y outcome, eta noise.')
        result = compare_mechanisms(a, b)
        self.assertTrue(result['candidate'])
        self.assertEqual(scalar(result)['status'], 'match')
        component = next(c for c in result['components'] if c['name'] == 'Distribution declarations')
        self.assertEqual(component['status'], 'different')

    def test_exponents_are_not_masked(self):
        a, b = proposal('Y=A X^2'), proposal('Y=A X^3')
        result = compare_mechanisms(a, b)
        self.assertFalse(result['candidate'])
        self.assertEqual(scalar(result)['status'], 'different')

    def test_missing_content_never_counts_as_agreement(self):
        result = compare_mechanisms(proposal('', roles=''), proposal('', roles=''))
        self.assertFalse(result['candidate'])
        for component in result['components']:
            if component['name'] != 'Scenario scope':
                self.assertEqual(component['status'], 'unknown')

    def test_roles_must_be_declared_to_rename_treatment(self):
        a, b = proposal('Y=A X', roles=''), proposal('Y=T X', roles='')
        self.assertFalse(compare_mechanisms(a, b)['candidate'])

    def test_multiple_covariates_are_not_collapsed(self):
        a = proposal('Y=A X', roles='X covariate, Z covariate, A treatment, Y outcome.')
        b = proposal('Y=A Z', roles='X covariate, Z covariate, A treatment, Y outcome.')
        self.assertFalse(compare_mechanisms(a, b)['candidate'])
        self.assertIn('Ambiguous', ' '.join(analyze(a)['warnings']))

    def test_multiple_scenarios_and_redefinitions_disable_substitution(self):
        for p in (proposal('b(x)=x; b(x)=2x; Y=b(X)+A'),
                  proposal('Y=c A X', **{'Draw order and scenarios': 'Scenario 1 and Scenario 2.',
                                         'Structural equations': '| c | scale | c=2 |\n| c | scale | c=3 |'}),
                  proposal('Y=A X', **{'Draw order and scenarios': 'We consider two scenarios.'})):
            result = analyze(p)
            self.assertFalse(result['polynomials'])
            self.assertTrue(result['warnings'])

    def test_literal_evidence_survives_unsupported_syntax(self):
        p = proposal(r'Y=\sin(X)+A')
        result = compare_mechanisms(p, p)
        self.assertTrue(result['candidate'])
        self.assertFalse(analyze(p)['polynomials'])
        self.assertIn('unknown', ' '.join(result['warnings']))

    def test_no_proposal_code_executes(self):
        with tempfile.TemporaryDirectory() as directory:
            sentinel = Path(directory) / 'executed'
            code = "Y=__import__('pathlib').Path(%r).touch()" % str(sentinel)
            result = analyze(proposal(code))
            self.assertFalse(result['polynomials'])
            self.assertFalse(sentinel.exists())

    def test_bounded_parser_adversarial_inputs(self):
        for expression in ('X^999999', '(X+1)^12*(X+2)^12', '1/0', 'X^(-1)',
                           '(' * 100 + 'X' + ')' * 100, 'f(X)', 'exp(X)',
                           'X[' + '0' + ']', '1' * 1000):
            with self.subTest(expression=expression):
                result = analyze(proposal('Y=' + expression))
                self.assertFalse(result['polynomials'])
                self.assertTrue(result['warnings'])

    def test_generic_draws_alone_do_not_trigger_retrieval(self):
        a = proposal(r'X \sim N(0,1); A \sim Bernoulli(0.5)')
        self.assertFalse(compare_mechanisms(a, a)['candidate'])

    def test_unknown_multiletter_symbol_is_not_split(self):
        a = proposal('Y=AB X', roles='')
        b = proposal('Y=A B X', roles='')
        self.assertFalse(compare_mechanisms(a, b)['candidate'])

    def test_declared_multiletter_parameter_is_not_split(self):
        a = proposal('Y=AB X', **{'Structural equations': '| AB | scale | AB=2 |'})
        b = proposal('Y=2X')
        self.assertEqual(scalar(compare_mechanisms(a, b))['status'], 'match')

    def test_private_metadata_is_not_proposal_text(self):
        p = proposal('Y=2AX', _references={'url': 'ignored'})
        self.assertTrue(analyze(p)['polynomials'])

    def test_exponent_changes_retrieved_only_as_heuristic(self):
        a, b = proposal('Y=A c X^2+epsilon'), proposal('Y=A c X^3+epsilon')
        result = compare_mechanisms(a, b)
        self.assertTrue(result['candidate'])
        self.assertEqual(scalar(result)['status'], 'different')
        self.assertIn('Heuristic', ' '.join(result['evidence']))

    def test_index_ranges_are_not_structural_assignments(self):
        record = analyze(proposal(r'Y=AX; i=1,\ldots,n'))
        self.assertNotIn('i', record['polynomials'])

    def test_latex_spacing_is_not_statement_boundary(self):
        record = analyze(proposal(r'Y=A\,X + 1; \quad j=1,\ldots,n'))
        self.assertEqual(len(record['formula_blocks']), 1)
        self.assertNotIn('j', record['polynomials'])
        self.assertEqual(scalar(compare_mechanisms(proposal(r'Y=A\,X+1'), proposal('Y=A X+1')))['status'], 'match')

    def test_undefined_uppercase_function_is_unknown(self):
        for function in ('F', 'N'):
            record = analyze(proposal('Y=' + function + '(X)'))
            self.assertFalse(record['polynomials'])
        self.assertTrue(analyze(proposal('Y=A(X+1)'))['polynomials'])

    def test_auxiliary_fanout_has_shared_work_limit(self):
        functions = ['f0(x)=x']
        functions += [f'f{i}(x)=' + '+'.join([f'f{i-1}(x)'] * 30) for i in range(1, 8)]
        record = analyze(proposal(';'.join(functions) + ';Y=f7(X)'))
        self.assertFalse(record['polynomials'])
        self.assertIn('budget', ' '.join(record['warnings']))

    def test_recursive_auxiliary_does_not_loop(self):
        self.assertFalse(analyze(proposal('h(x)=h(x); Y=h(X)'))['polynomials'])

    def test_core_component_differences_are_independent_of_algebra(self):
        a = proposal('Y=2AX', **{'Assumptions': 'Independent errors.'})
        b = proposal('Y=A X+X A', **{'Assumptions': 'Correlated errors.'})
        result = compare_mechanisms(a, b)
        self.assertEqual(scalar(result)['status'], 'match')
        self.assertEqual(next(c for c in result['components'] if c['name'] == 'Assumptions')['status'], 'different')


if __name__ == '__main__':
    unittest.main()
