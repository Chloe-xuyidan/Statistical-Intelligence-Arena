"""Regression cases for real Markdown bindings and conservative math evidence."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from check_dgp_similarity import extract, report
from dgp_mechanisms import analyze, compare_mechanisms


def document(equations, table='', roles='X baseline, A treatment, Y outcome.', draw='One scenario.'):
    return ('## Variables and data-generating process\n'
            '- **Variables and observed input.** ' + roles + '\n'
            '- **Draw order and scenarios.** ' + draw + '\n'
            '### Structural equations\n```math\n' + equations + '\n```\n' + table)


def read(equations, table='', **kwargs):
    return extract(document(equations, table, **kwargs), 'a.md')


class BindingTests(unittest.TestCase):
    def test_single_scenario_prose_does_not_disable_math(self):
        p = read('Y=c A X', '| c | Effect scale | c=2 |',
                 draw='One scenario with fixed parameters; scenario settings remain constant.')
        self.assertTrue(analyze(p)['polynomials'])

    def test_latex_subscripts_auxiliary_and_annotated_parameter(self):
        a = read(r'\mu_0(x)=1+2x_1+x_2; Q_0(x,a)=\mu_0(x)+c a x_1; Y_i=Q_0(X_i,2A_i-1).',
                 '| $c$ | Effect scale | $c=0.5$, fixed by the source. |',
                 roles='X_i covariate, A_i treatment, Y_i outcome.')
        b = read('Y_i=1+2X_{i,1}+X_{i,2}+0.5(2A_i-1)X_{i,1}',
                 roles='X_i covariate, A_i treatment, Y_i outcome.')
        result = compare_mechanisms(a, b)
        self.assertTrue(any(c['status'] == 'match' and c['name'].startswith('Scalar equation') for c in result['components']), result)
        self.assertEqual(analyze(a)['parameters']['c'], '1/2')

    def test_symbolic_agreement_and_bound_difference_both_reported(self):
        a = read('Y=c A X', '| c | Effect scale | c=2 |')
        b = read('Y=c A X', '| c | Effect scale | c=3 |')
        components = compare_mechanisms(a, b)['components']
        self.assertTrue(any(c['name'].startswith('Before parameter binding') and c['status'] == 'match' for c in components))
        self.assertTrue(any(c['name'].startswith('Scalar equation') and c['status'] == 'different' for c in components))
        self.assertTrue(any('c' in c['detail'] and '2' in c['detail'] and '3' in c['detail'] for c in components if c['name'] == 'Parameter bindings'))

    def test_noise_name_alone_is_not_removed(self):
        a, b = read('Y=A X+epsilon'), read('Y=A X+eta')
        components = compare_mechanisms(a, b)['components']
        self.assertFalse(any(c['status'] == 'match' for c in components if c['name'].startswith('Scalar equation')))

    def test_declared_noise_roles_can_match_without_claiming_laws(self):
        a = read('Y=A X+epsilon', roles='X baseline, A treatment, Y outcome, epsilon noise.')
        b = read('Y=A X+eta', roles='X baseline, A treatment, Y outcome, eta noise.')
        result = compare_mechanisms(a, b)
        self.assertTrue(any(c['status'] == 'match' for c in result['components'] if c['name'].startswith('Scalar equation')))
        self.assertEqual(next(c for c in result['components'] if 'joint law' in c['name'])['status'], 'unknown')

    def test_conflicting_annotated_parameters_are_not_bound(self):
        p = read('Y=c A X', '| c | scale | $c=2$, first setting. |\n| c | scale | $c=3$, second setting. |')
        self.assertFalse(analyze(p)['polynomials'])

    def test_unsupported_parameter_expression_is_not_partially_bound(self):
        p = read('Y=c A X', '| c | scale | $c=2+X$, varies with X. |')
        self.assertNotIn('c', analyze(p)['parameters'])

    def test_explicit_scenarios_bind_locally_and_preserve_shared_function(self):
        text = ('## Variables and data-generating process\n- **Variables and observed input.** X baseline, A treatment, Y outcome.\n'
                '### Structural equations\n```math\nb(x)=1+x\n```\n'
                '#### Scenario 1\n```math\nY=b(X)+c A X\n```\n| c | scale | c=2 |\n'
                '#### Scenario 2\n```math\nY=b(X)+c A X\n```\n| c | scale | c=3 |\n')
        a = analyze(extract(text, 'a.md'))
        scenarios = a.get('scenarios', {})
        self.assertEqual(set(scenarios), {'Scenario 1', 'Scenario 2'})
        self.assertEqual(scenarios['Scenario 1']['parameters']['c'], '2')
        self.assertEqual(scenarios['Scenario 2']['parameters']['c'], '3')
        result = compare_mechanisms(a, read('Y=1+X+3 A X'))
        matches = [c for c in result['components'] if 'Scalar equation' in c['name'] and c['status'] == 'match']
        self.assertEqual(len(matches), 1, result)
        self.assertIn('Scenario 2', matches[0]['name'])

    def test_local_scope_overrides_shared_parameter_without_leaking(self):
        text = ('## Variables and data-generating process\n'
                '### Structural equations\n| c | scale | c=1 |\n'
                '#### Scenario 1\n```math\nY=c X\n```\n| c | scale | c=2 |\n'
                '#### Scenario 2\n```math\nY=c X\n```\n')
        scopes = analyze(extract(text, 'a.md'))['scenarios']
        self.assertEqual(scopes['Scenario 1']['parameters'].get('c'), '2')
        self.assertEqual(scopes['Scenario 2']['parameters'].get('c'), '1')
        self.assertTrue(scopes['Scenario 1']['polynomials'])

    def test_repeated_scenario_labels_do_not_merge_bindings(self):
        text = ('## Variables and data-generating process\n### Structural equations\n'
                '#### Scenario 1\n```math\nY=c X\n```\n| c | scale | c=2 |\n'
                '#### Scenario 1\n```math\nZ=d X\n```\n| d | scale | d=3 |\n')
        result = analyze(extract(text, 'a.md'))
        self.assertFalse(result['polynomials'])

    def test_symbolic_multiletter_parameter_is_not_product_of_roles(self):
        p = read('Y=AB X', '| AB | scale | AB=2 |', roles='A treatment, B baseline, Y outcome.')
        serialized = str(analyze(p).get('symbolic_polynomials', {}))
        self.assertIn("'AB'", serialized)
        self.assertNotIn("'TREATMENT'", serialized)

    def test_real_qian_proposal_matches_hand_expansion_and_changes_differ(self):
        root = Path(__file__).resolve().parents[1] / 'data-submissions/simulated-dgp/submissions'
        a = extract((root / 'cate-qian-murphy-2011-linear-effect-v1.md').read_text(), 'a.md')
        # Independently expand mu0 + .424*(1-x1-x2)*(2A-1).
        expanded = (r'Y_i=0.576+2.424X_{i,1}+1.424X_{i,2}+0.5X_{i,3}'
                    r'+0.848A_i-0.848A_i X_{i,1}-0.848A_i X_{i,2}+\epsilon_{Y,i}')
        b = {'fields': dict(a.fields), 'equations': expanded}
        result = compare_mechanisms(a, b)
        self.assertTrue(any(c['status'] == 'match' for c in result['components'] if c['name'].startswith('Scalar equation')))
        b['equations'] = expanded.replace('0.848A_i-', '0.849A_i-', 1)
        result = compare_mechanisms(a, b)
        self.assertTrue(any(c['status'] == 'different' for c in result['components'] if c['name'].startswith('Scalar equation')))

    def test_constant_equation_parameter_is_bound_and_conflict_is_unknown(self):
        a = read('c=2; Y=c A X')
        b = read('Y=2 A X')
        components = compare_mechanisms(a, b)['components']
        outcome = next(c for c in components if c['name'] == 'Scalar equation: OUTCOME')
        self.assertEqual(outcome['status'], 'match')
        conflicting = read('c=2; Y=c A X', '| c | scale | c=3 |')
        self.assertFalse(analyze(conflicting)['polynomials'])

    def test_structural_scenario_prose_prevents_mixed_binding(self):
        a = read('Y=c X', 'Scenario 1 uses c=2. Scenario 2 uses c=3.\n| c | scale | c=2 |')
        self.assertFalse(analyze(a)['polynomials'])

    def test_duplicate_formal_arguments_are_unknown(self):
        a = read('f(x,x)=x; Y=f(X,A)')
        self.assertFalse(analyze(a)['polynomials'])

    def test_literal_role_names_do_not_alias_declared_roles(self):
        a, b = read('Y=X+NOISE'), read('Y=X')
        result = compare_mechanisms(a, b)
        self.assertFalse(any(c['status'] == 'match' for c in result['components'] if c['name'].startswith('Scalar equation')))
        a, b = read('Y=TREATMENT X'), read('Y=A X')
        result = compare_mechanisms(a, b)
        self.assertFalse(any(c['status'] == 'match' for c in result['components'] if c['name'].startswith('Scalar equation')))

    def test_unsupported_second_parameter_declaration_invalidates_binding(self):
        for table in ('| c | scale | c=2 |\n| c | scale | $c=2+X$, varies. |',
                      '| c | scale | $c=2+X$, varies. |\n| c | scale | c=2 |'):
            a = read('Y=c X', table)
            self.assertFalse(analyze(a)['polynomials'])

    def test_comment_has_no_coverage_section_but_keeps_comparison(self):
        a = read(r'Y=\sin(X)+A')
        b = extract(document(r'Y=\sin(X)+A'), 'b.md')
        text = report(a, [b])
        self.assertNotIn('Coverage and limitations', text)
        self.assertNotIn('coverage notice', text)
        self.assertIn('Component comparison', text)
        self.assertIn('unknown', text)
