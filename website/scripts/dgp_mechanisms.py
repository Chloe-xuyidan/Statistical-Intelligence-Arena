"""Conservative, bounded mechanism evidence; never execute proposal contents.

The scalar representation covers sums/products and nonnegative integer powers,
constant division, and explicitly defined one-argument auxiliary functions. It
is deliberately not a general LaTeX parser. A match is retrieval evidence, never
proof that two complete DGPs (including their distributions) are equivalent.
"""
from __future__ import annotations

from fractions import Fraction
import re

CORE = ('Population and sampling', 'Variables and observed input',
        'Draw order and scenarios', 'Variables and causal structure', 'Assumptions')
MAX_TEXT = 100_000
MAX_EXPR = 2_000
MAX_TOKENS = 300
MAX_TERMS = 128
MAX_POWER = 12
MAX_BITS = 256
NOISE = {'epsilon', 'varepsilon', 'eps', 'eta'}


class Unsupported(ValueError):
    pass


def normalize(text):
    """Whitespace/presentation normalization that preserves names and values."""
    text = re.sub(r'\\(?:begin|end)\{(?:aligned|align\*?|equation\*?)\}', '', text)
    text = re.sub(r'\\(?:left|right)\b|\\[,;! ]', '', text)
    text = text.replace(r'\dfrac', r'\frac').replace(r'\tfrac', r'\frac')
    text = re.sub(r'([_^])\{([A-Za-z0-9]+)\}', r'\1\2', text)
    return ' '.join(re.findall(r'\\[A-Za-z]+|[A-Za-z]+|\d+(?:\.\d+)?|[^\s]', text.replace('&', '')))


def _bounded(poly):
    poly = {m: v for m, v in poly.items() if v}
    if len(poly) > MAX_TERMS or any(v.numerator.bit_length() > MAX_BITS or
                                   v.denominator.bit_length() > MAX_BITS for v in poly.values()):
        raise Unsupported('polynomial resource limit')
    return poly


def _add(a, b):
    out = dict(a)
    for m, v in b.items():
        out[m] = out.get(m, Fraction()) + v
    return _bounded(out)


def _mul(a, b):
    if len(a) * len(b) > MAX_TERMS * 4:
        raise Unsupported('polynomial expansion limit')
    out = {}
    for x, vx in a.items():
        for y, vy in b.items():
            powers = dict(x)
            for name, exponent in y:
                powers[name] = powers.get(name, 0) + exponent
            if sum(powers.values()) > MAX_POWER:
                raise Unsupported('polynomial degree limit')
            m = tuple(sorted(powers.items()))
            out[m] = out.get(m, Fraction()) + vx * vy
    return _bounded(out)


def _symbol(name):
    return {((name, 1),): Fraction(1)}


def _latex(text):
    text = re.sub(r'\\(?:left|right)\b|\\[,;! ]', '', text).replace('&', '')
    text = re.sub(r'\\(?:mathrm|operatorname|mathcal)\{([A-Za-z]+)\}', r'\1', text)
    for _ in range(8):
        changed = re.sub(r'\\(?:dfrac|tfrac|frac)\{([^{}]+)\}\{([^{}]+)\}', r'((\1)/(\2))', text)
        if changed == text:
            break
        text = changed
    text = re.sub(r'\\(epsilon|varepsilon|eta|alpha|beta|gamma|tau|sigma)\b', r'\1', text)
    text = text.replace(r'\cdot', '*').replace(r'\times', '*').replace('−', '-')
    text = re.sub(r'_\{([A-Za-z0-9]+)\}', r'_\1', text)
    return text.replace('{', '(').replace('}', ')').strip().strip('$')


class _Parser:
    def __init__(self, text, parameters, roles, functions, local=None, stack=(), budget=None):
        self.budget = budget if budget is not None else [4000]
        self.budget[0] -= 1
        if self.budget[0] < 0:
            raise Unsupported("shared expression work budget exhausted")
        text = _latex(text)
        if len(text) > MAX_EXPR or len(stack) > 8:
            raise Unsupported('expression size/recursion limit')
        self.tokens = re.findall(r'\d+(?:\.\d+)?|\.[0-9]+|[A-Za-z][A-Za-z0-9_]*|[^\s]', text)
        # Conventional adjacent single uppercase scalar symbols: 2TX -> 2*T*X.
        self.tokens = [part for token in self.tokens for part in
                       (list(token) if re.fullmatch(r'[A-Z]{2,6}', token) and
                        token not in parameters and token not in roles and token not in functions and
                        token not in (local or {}) and all(c in roles or c in parameters for c in token)
                        else [token])]
        if len(self.tokens) > MAX_TOKENS:
            raise Unsupported('token limit')
        self.pos = 0
        self.parameters, self.roles, self.functions = parameters, roles, functions
        self.local, self.stack = local or {}, stack
        self.depth = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else ''

    def pop(self):
        value = self.peek()
        self.pos += 1
        return value

    def parse(self):
        result = self.sum()
        if self.peek():
            raise Unsupported('unsupported token ' + self.peek()[:30])
        return result

    def sum(self):
        self.depth += 1
        if self.depth > 30:
            raise Unsupported('parenthesis nesting limit')
        value = self.product()
        while self.peek() in ('+', '-'):
            sign = self.pop()
            right = self.product()
            value = _add(value, right if sign == '+' else _mul({(): Fraction(-1)}, right))
        self.depth -= 1
        return value

    def product(self):
        value = self.unary()
        while self.peek():
            op = self.peek()
            implicit = op == '(' or bool(re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*|\d+(?:\.\d+)?|\.[0-9]+', op))
            if op not in ('*', '/') and not implicit:
                break
            if not implicit:
                self.pop()
            right = self.unary()
            if op == '/':
                if set(right) != {()} or not right[()]:
                    raise Unsupported('division requires a nonzero scalar constant')
                right = {(): 1 / right[()]}
            value = _mul(value, right)
        return value

    def unary(self):
        if self.peek() in ('+', '-'):
            sign = self.pop()
            # Bound consecutive signs independently of parenthesis nesting.
            if self.peek() in ('+', '-'):
                raise Unsupported('repeated unary signs')
            value = self.power()
            return value if sign == '+' else _mul({(): Fraction(-1)}, value)
        return self.power()

    def power(self):
        value = self.atom()
        if self.peek() == '^':
            self.pop()
            exponent = self.atom()
            number = exponent.get((), Fraction()) if not (set(exponent) - {()}) else Fraction(-1)
            if number.denominator != 1 or not 0 <= number <= MAX_POWER:
                raise Unsupported('power must be a bounded nonnegative integer')
            out = {(): Fraction(1)}
            for _ in range(int(number)):
                out = _mul(out, value)
            value = out
        return value

    def atom(self):
        self.budget[0] -= 1
        if self.budget[0] < 0:
            raise Unsupported("shared expression work budget exhausted")
        token = self.pop()
        if token == '(':
            result = self.sum()
            if self.pop() != ')':
                raise Unsupported('unclosed parentheses')
            return result
        if re.fullmatch(r'\d+(?:\.\d+)?|\.[0-9]+', token):
            if len(token) > 70:
                raise Unsupported('numeric size limit')
            return _bounded({(): Fraction(token)})
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', token):
            raise Unsupported('unsupported scalar syntax')
        if token in self.functions and self.peek() == '(':
            if token in self.stack:
                raise Unsupported('cyclic auxiliary functions')
            self.pop()
            arg = self.sum()
            if self.pop() != ')':
                raise Unsupported('unsupported function arguments')
            formal, body = self.functions[token]
            return _Parser(body, self.parameters, self.roles, self.functions,
                           {formal: arg}, self.stack + (token,), self.budget).parse()
        if self.peek() == '(' and token not in self.parameters and token not in self.roles and token not in self.local:
            raise Unsupported('undefined function ' + token)
        if token in self.local:
            return self.local[token]
        if token in self.parameters:
            return {(): self.parameters[token]}
        return _symbol(self.roles.get(token, token))


def _statements(text):
    text = re.sub(r'\\[,;! ]|\\(?:quad|qquad)\b', ' ', text)
    text = re.sub(r'\\(?:begin|end)\{(?:aligned|align\*?|equation\*?)\}', '', text)
    text = text.replace('\\\\', '\n').replace('&', '')
    parts, start, depth = [], 0, 0
    for i, c in enumerate(text):
        if c in '({[':
            depth += 1
        elif c in ')}]':
            depth = max(0, depth - 1)
        elif c in ',;\n' and depth == 0:
            if text[start:i].strip():
                parts.append(text[start:i].strip().strip('$'))
            start = i + 1
    if text[start:].strip():
        parts.append(text[start:].strip().strip('$'))
    return parts


def _roles(fields):
    text = '\n'.join(fields.get(k, '') for k in ('Variables and causal structure', 'Variables and observed input'))
    text = text.replace('$', '').replace('`', '')
    roles, ambiguous = {}, set()
    labels = {'treatment': 'TREATMENT', 'outcome': 'OUTCOME', 'covariate': 'COVARIATE',
              'baseline': 'COVARIATE', 'noise': 'NOISE', 'error': 'NOISE'}
    for label, role in labels.items():
        for pattern in (r'\b([A-Za-z][A-Za-z0-9_]*)\s*(?:is\s+(?:the\s+|a\s+)?|[:=]\s*)?' + label + r'\b',
                        r'\b' + label + r'\s*(?:variable\s+)?(?:is\s+|[:=]\s*)?([A-Za-z][A-Za-z0-9_]*)\b'):
            for match in re.finditer(pattern, text, re.I):
                symbol = match[1]
                if len(symbol) > 1 and symbol.lower() not in NOISE:
                    continue
                if symbol in roles and roles[symbol] != role:
                    ambiguous.add(symbol)
                roles[symbol] = role
    # Multiple covariates/treatments cannot be silently collapsed to one scalar.
    for role in set(roles.values()):
        names = [k for k, v in roles.items() if v == role]
        if len(names) > 1:
            ambiguous.update(names)
    return {k: v for k, v in roles.items() if k not in ambiguous}, ambiguous


def _serial(poly):
    return tuple((m, str(v)) for m, v in sorted(poly.items()))


def analyze(proposal):
    """Extract independent representations from an object with fields/equations."""
    if isinstance(proposal, dict) and proposal.get('_mechanism_analysis'):
        return proposal
    fields = proposal.get('fields', {}) if isinstance(proposal, dict) else proposal.fields
    equations = proposal.get('equations', '') if isinstance(proposal, dict) else proposal.equations
    fields = {k: v for k, v in fields.items() if isinstance(v, str) and not k.startswith('_')}
    warnings = []
    if len(equations) + sum(len(str(v)) for v in fields.values()) > MAX_TEXT:
        return dict(_mechanism_analysis=True, formula_blocks=[], parameters={}, roles={},
                    polynomials={}, structures={}, distributions=[], core={}, scope='unknown',
                    warnings=['Mechanism input exceeds the bounded analysis limit.'])
    combined = '\n'.join(fields.values()) + '\n' + equations
    scenario_labels = set(re.findall(r'\bscenario\s+([A-Za-z0-9]+)', combined, re.I))
    multi = len(scenario_labels) > 1 or bool(re.search(r'\b(?:multiple|several|two|three|four|\d+)\s+scenarios\b', combined, re.I))
    if multi:
        warnings.append('Multiple scenarios detected; scalar substitutions are disabled to avoid mixing scenarios.')
    roles, ambiguous = _roles(fields)
    if ambiguous:
        warnings.append('Ambiguous variable roles remain literal: ' + ', '.join(sorted(ambiguous)))
    parameters, conflicting = {}, set()
    for line in combined.splitlines():
        if not line.lstrip().startswith('|'):
            continue
        cells = [c.strip().strip('$').strip() for c in line.strip().strip('|').split('|')]
        if len(cells) != 3 or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', cells[0]):
            continue
        symbol, _, setting = cells
        setting = re.sub(r'^' + re.escape(symbol) + r'\s*=\s*', '', setting)
        if not re.fullmatch(r'[+-]?\d+(?:\.\d+)?(?:\s*/\s*\d+)?', setting):
            continue
        try:
            pieces = setting.replace(' ', '').split('/')
            value = Fraction(pieces[0]) / (Fraction(pieces[1]) if len(pieces) == 2 else 1)
            if value.numerator.bit_length() > MAX_BITS or value.denominator.bit_length() > MAX_BITS:
                raise ValueError()
            if symbol in parameters and parameters[symbol] != value:
                conflicting.add(symbol)
            parameters[symbol] = value
        except (ValueError, ZeroDivisionError):
            warnings.append('Unsupported parameter value: ' + symbol)
    for symbol in conflicting:
        del parameters[symbol]
    if conflicting:
        multi = True
        warnings.append('Conflicting parameter bindings; scalar substitutions disabled.')
    # Index ranges are declarations, not constant-valued structural equations.
    equations_for_split = re.sub(r'\\[,;! ]|\\(?:quad|qquad)\b', ' ', equations)
    scalar_equations = re.sub(r'\b[A-Za-z]\s*=\s*[0-9]+\s*,\s*(?:\\(?:ldots|cdots)|\.\.\.|…)\s*,\s*[A-Za-z0-9_]+', '', equations_for_split)
    statements = _statements(scalar_equations)
    if len(statements) > 500:
        warnings.append('Formula component limit reached; comparison is incomplete.')
        statements = statements[:500]
    formulas = sorted(set(normalize(s) for s in statements if s.strip()))
    distributions = [normalize(s) for s in statements if re.search(r'\\sim\b|~|∼', s)]
    functions, assignments, duplicate = {}, {}, set()
    for statement in statements:
        matched = re.fullmatch(r'\s*([A-Za-z][A-Za-z0-9_]*)(?:\(\s*([A-Za-z])\s*\))?\s*=\s*(.+)', statement)
        if not matched:
            if '=' in statement:
                warnings.append('Unsupported equation retained only as literal evidence: ' + statement[:100])
            continue
        name, argument, body = matched.groups()
        if name in assignments or name in functions:
            duplicate.add(name)
        if argument:
            functions[name] = (argument, body)
        else:
            assignments[name] = body
    if duplicate:
        multi = True
        warnings.append('Repeated definitions may be scenario-specific; scalar substitutions disabled: ' + ', '.join(sorted(duplicate)))
    polynomials, structures = {}, {}
    work_budget = [4000]
    if not multi:
        for name, body in assignments.items():
            try:
                poly = _Parser(body, parameters, roles, functions, budget=work_budget).parse()
                component = roles.get(name, name)
                # Only additive conventional noise terms are removed from the mean.
                # Their laws and independence remain a separate, unresolved component.
                deterministic = {}
                for monomial, value in poly.items():
                    if len(monomial) == 1 and monomial[0][1] == 1 and value == 1 and (monomial[0][0] in NOISE or monomial[0][0] == 'NOISE'):
                        continue
                    deterministic[monomial] = value
                polynomials[component] = _serial(deterministic)
                structures[component] = tuple(sorted(deterministic))
            except (Unsupported, RecursionError, ValueError, ZeroDivisionError) as exc:
                warnings.append('Scalar parsing unknown for ' + name + ': ' + str(exc)[:100])
    if not polynomials:
        warnings.append('No supported scalar assignment comparison; literal evidence remains available.')
    return dict(_mechanism_analysis=True, formula_blocks=formulas, parameters={k: str(v) for k, v in parameters.items()},
                roles=roles, polynomials=polynomials, structures=structures, distributions=distributions,
                core={k: normalize(fields.get(k, '')) for k in CORE}, scope='multiple/unknown' if multi else 'single/unspecified',
                warnings=list(dict.fromkeys(warnings)))


def compare_mechanisms(a, b):
    """Return advisory evidence and component states, accepting proposals or analyses."""
    a, b = analyze(a), analyze(b)
    evidence, components = [], []
    # Shared marginal draws/randomization alone are too generic for retrieval.
    common = sorted((set(a['formula_blocks']) & set(b['formula_blocks'])) -
                    set(a['distributions']) - set(b['distributions']))
    common = [formula for formula in common if '=' in formula and
              len(re.findall(r'[A-Za-z]+', formula)) >= 3]
    if common:
        evidence.append('Exact normalized formula component overlap: ' + str(len(common)) + ' component(s).')
    # Retrieval-only structure view: numbers are generalized here, never in
    # scalar algebra or reported parameters. Generic distribution draws excluded.
    def token_structure(record):
        result = set()
        for formula in record['formula_blocks']:
            tokens = formula.split()
            if formula in record['distributions'] or '=' not in tokens or not 8 <= len(tokens) <= MAX_TOKENS:
                continue
            tokens = ['NUMBER' if re.fullmatch(r'\d+(?:\.\d+)?', t) else t for t in tokens]
            result.update(zip(tokens, tokens[1:], tokens[2:]))
        return result
    ash, bsh = token_structure(a), token_structure(b)
    score = len(ash & bsh) / len(ash | bsh) if ash or bsh else 0
    if score >= 0.6 and not common:
        evidence.append(f'Heuristic formula-token structure candidate: trigram overlap {score:.2f}; numeric tokens generalized only for retrieval, not equation equivalence.')
    for key in sorted(set(a['polynomials']) | set(b['polynomials'])):
        x, y = a['polynomials'].get(key), b['polynomials'].get(key)
        if x is None or y is None:
            status, detail = 'unknown', 'Supported scalar expression is missing on one side.'
        elif x == y:
            status, detail = 'match', 'Deterministic scalar projection agrees with coefficients preserved; any additive conventional noise was excluded and its law remains separate.'
            if x and any(monomial for monomial, coefficient in x):
                evidence.append('Deterministic scalar projection agreement for ' + key + ': ' + repr(x))
        elif a['structures'][key] == b['structures'][key]:
            status, detail = 'different', 'Polynomial monomial structure agrees, but numerical coefficients differ.'
            evidence.append('Structure-only candidate for ' + key + '; coefficient values differ: ' + repr(x) + ' versus ' + repr(y))
        else:
            status, detail = 'different', 'Supported polynomial terms or exponents differ.'
        components.append(dict(name='Scalar equation: ' + key, status=status, detail=detail))
    for key in CORE:
        x, y = a['core'].get(key), b['core'].get(key)
        status = 'unknown' if not x or not y else 'match' if x == y else 'different'
        components.append(dict(name=key, status=status, detail='Literal core text comparison; no semantic inference.'))
    x, y = a['distributions'], b['distributions']
    components.append(dict(name='Distribution declarations', status='unknown' if not x or not y else 'match' if x == y else 'different',
                           detail='Only explicit distribution text is compared; omitted laws remain unknown.'))
    components.append(dict(name='Noise independence and complete joint law', status='unknown',
                           detail='Scalar algebra and marginal declarations do not establish the full joint law or independence.'))
    components.append(dict(name='Scenario scope', status='unknown',
                           detail='Multiple/repeated definitions disable scalar comparisons; scenario completeness is not proved.'))
    return dict(candidate=bool(evidence), evidence=evidence, components=components,
                warnings=list(dict.fromkeys(a['warnings'] + b['warnings'] +
                    ['Mechanism matches are review candidates, not proof of complete DGP equivalence.'])))
