"""Conservative, bounded mechanism evidence; never execute proposal contents.

The scalar representation covers sums/products and nonnegative integer powers,
constant division, and explicitly defined auxiliary functions with bounded arity. It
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
IDENTIFIER = r'[A-Za-z][A-Za-z0-9_]*'
GREEK = r'epsilon|varepsilon|eta|alpha|beta|gamma|tau|sigma|mu|nu|theta|delta|rho|lambda|phi|psi|pi'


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
    text = re.sub(r'\\(' + GREEK + r')(?![A-Za-z])', r'\1', text)
    text = text.replace(r'\cdot', '*').replace(r'\times', '*').replace('−', '-')
    text = re.sub(r'_\{([A-Za-z0-9]+(?:\s*,\s*[A-Za-z0-9]+)*)\}',
                  lambda m: '_' + re.sub(r'\s*,\s*', '_', m[1]), text)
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
            arguments = [self.sum()]
            while self.peek() == ',':
                self.pop()
                arguments.append(self.sum())
                if len(arguments) > 8:
                    raise Unsupported('function arity limit')
            if self.pop() != ')':
                raise Unsupported('unsupported function arguments')
            formals, body = self.functions[token]
            if len(set(formals)) != len(formals):
                raise Unsupported('duplicate formal arguments')
            if len(formals) != len(arguments):
                raise Unsupported('function arity mismatch')
            return _Parser(body, self.parameters, self.roles, self.functions,
                           dict(zip(formals, arguments)), self.stack + (token,), self.budget).parse()
        if self.peek() == '(' and token not in self.parameters and token not in self.roles and token not in self.local:
            raise Unsupported('undefined function ' + token)
        if token in self.local:
            return self.local[token]
        # A coordinate x_1 in f(x) follows a plain vector argument X_i as
        # X_{i,1}. Never substitute coordinates of a polynomial argument.
        for formal, argument in self.local.items():
            if token.startswith(formal + '_'):
                if len(argument) != 1:
                    raise Unsupported('coordinate requires a plain symbolic argument')
                monomial, coefficient = next(iter(argument.items()))
                if coefficient != 1 or len(monomial) != 1 or monomial[0][1] != 1:
                    raise Unsupported('coordinate requires a plain symbolic argument')
                return _symbol(monomial[0][0] + token[len(formal):])
        if token in self.parameters:
            value = self.parameters[token]
            return value if isinstance(value, dict) else {(): value}
        for symbol, role in self.roles.items():
            if token.startswith(symbol + '_'):
                return _symbol('role:' + role + token[len(symbol):])
        return _symbol('role:' + self.roles[token] if token in self.roles else token)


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
    text = _latex(text.replace('$', '').replace('`', ''))
    roles, ambiguous = {}, set()
    labels = {'treatment': 'TREATMENT', 'outcome': 'OUTCOME', 'covariate': 'COVARIATE',
              'baseline': 'COVARIATE', 'noise': 'NOISE', 'error': 'NOISE'}
    # Require an explicit short declaration. Do not infer roles from letter names
    # or arbitrary prose adjacent to "treatment", "outcome", etc.
    for label, role in labels.items():
        patterns = (r'(?:^|[,;.\n])\s*(' + IDENTIFIER + r')\s+(?:is\s+(?:the\s+|a\s+)?(?:randomized\s+|continuous\s+)?)?' + label + r'\b',
                    r'\b' + label + r'\s*(?:variable\s*)?[:=]\s*(' + IDENTIFIER + r')\b')
        for pattern in patterns:
            for match in re.finditer(pattern, text, re.I):
                symbol = match[1]
                if symbol in roles and roles[symbol] != role:
                    ambiguous.add(symbol)
                roles[symbol] = role
    for role in set(roles.values()):
        names = [k for k, v in roles.items() if v == role]
        if len(names) > 1:
            ambiguous.update(names)
    return {k: v for k, v in roles.items() if k not in ambiguous}, ambiguous


def _table_symbol(line):
    if not line.lstrip().startswith('|'):
        return None
    cells = [c.strip() for c in line.strip().strip('|').split('|')]
    if len(cells) != 3:
        return None
    symbol = _latex(cells[0].strip('$'))
    return symbol if re.fullmatch(IDENTIFIER, symbol) else None


def _parameter_setting(symbol, setting):
    """Accept an entire math span or plain value; never bind a numeric prefix."""
    setting = setting.strip()
    math = re.fullmatch(r'\$([^$]+)\$(?:\s*[,;.]\s*[^$]*)?', setting)
    if math:
        setting = math[1]
    setting = _latex(setting)
    setting = re.sub(r'^' + re.escape(symbol) + r'\s*=\s*', '', setting)
    # Use the bounded arithmetic parser, accepting only a scalar constant.
    if not re.fullmatch(r'[0-9.()+*/ -]+', setting):
        return None
    try:
        result = _Parser(setting, {}, {}, {}).parse()
        if set(result) - {()}:
            return None
        return result.get((), Fraction(0))
    except (Unsupported, RecursionError, ValueError, ZeroDivisionError):
        return None


def _has_multiple_scenarios(fields):
    text = '\n'.join(fields.get(k, '') for k in ('Draw order and scenarios', 'Population and sampling', 'Structural equations'))
    labels = re.findall(r'\bscenario\s+(\d+|(?-i:[A-Z]))\b', text, re.I)
    return len(set(labels)) > 1 or bool(re.search(r'\b(?:multiple|several|two|three|four|[2-9]|[1-9]\d+)\s+scenarios\b', text, re.I))



def _serial(poly):
    return tuple((m, str(v)) for m, v in sorted(poly.items()))


def analyze(proposal):
    """Extract independent representations from an object with fields/equations."""
    if isinstance(proposal, dict) and proposal.get('_mechanism_analysis'):
        return proposal
    fields = proposal.get('fields', {}) if isinstance(proposal, dict) else proposal.fields
    equations = proposal.get('equations', '') if isinstance(proposal, dict) else proposal.equations
    raw_fields = fields
    fields = {k: v for k, v in fields.items() if isinstance(v, str) and not k.startswith('_')}
    scopes = raw_fields.get('_math_scopes', [])
    if scopes:
        shared = scopes[0]
        scoped = {}
        for scope in scopes[1:17]:
            name = scope['name']
            if name in scoped:
                # Repeated labels cannot silently overwrite previous settings.
                fields['Draw order and scenarios'] = 'Multiple scenarios with repeated labels.'
                return analyze({'equations': equations, 'fields': fields})
            scoped_fields = dict(fields)
            # Explicit local parameter rows shadow the shared row, never other
            # local rows. Conflicting values within one scope still disable binding.
            local_symbols = {_table_symbol(line) for line in scope['text'] if _table_symbol(line)}
            inherited = [line for line in shared['text'] if _table_symbol(line) not in local_symbols]
            scoped_fields['Structural equations'] = '\n'.join(inherited + scope['text'])
            scoped_fields['_bound_scope'] = '\n'.join(scope['text'])
            scoped[name] = analyze({'equations': '\n'.join(shared['equations'] + scope['equations']), 'fields': scoped_fields})
        result = analyze({'equations': '', 'fields': {}})
        result['scenarios'] = scoped
        result['warnings'] = ['Explicit scenarios compared separately.']
        if len(scopes) > 17:
            result['warnings'].append('Scenario comparison limit reached.')
        return result
    warnings = []
    if len(equations) + sum(len(str(v)) for v in fields.values()) > MAX_TEXT:
        return dict(_mechanism_analysis=True, formula_blocks=[], parameters={}, roles={},
                    polynomials={}, structures={}, distributions=[], core={}, scope='unknown',
                    warnings=['Mechanism input exceeds the bounded analysis limit.'])
    scope_text = raw_fields.get('_bound_scope')
    multi = _has_multiple_scenarios(fields if scope_text is None else {'Structural equations': scope_text})
    if multi:
        warnings.append('Multiple scenarios detected; scalar substitutions are disabled to avoid mixing scenarios.')
    roles, ambiguous = _roles(fields)
    if ambiguous:
        warnings.append('Ambiguous variable roles remain literal: ' + ', '.join(sorted(ambiguous)))
    parameters, conflicting, unresolved = {}, set(), set()
    for line in fields.get('Structural equations', '').splitlines():
        if not line.lstrip().startswith('|'):
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) != 3:
            continue
        symbol = _latex(cells[0].strip('$'))
        if not re.fullmatch(IDENTIFIER, symbol):
            continue
        value = _parameter_setting(symbol, cells[2])
        if value is not None:
            if symbol in parameters and parameters[symbol] != value:
                conflicting.add(symbol)
            parameters[symbol] = value
        else:
            unresolved.add(symbol)
    conflicting.update(unresolved & parameters.keys())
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
        matched = re.fullmatch(r'\s*(' + IDENTIFIER + r')(?:\(\s*(' + IDENTIFIER + r'(?:\s*,\s*' + IDENTIFIER + r')*)\s*\))?\s*=\s*(.+)', _latex(statement).rstrip('.'))
        if not matched:
            if '=' in statement:
                warnings.append('Unsupported equation retained only as literal evidence: ' + statement[:100])
            continue
        name, argument, body = matched.groups()
        if name in assignments or name in functions:
            duplicate.add(name)
        if argument:
            functions[name] = (tuple(x.strip() for x in argument.split(',')), body)
        else:
            assignments[name] = body
    # Explicit scalar constant equations are bindings too. Retain the symbolic
    # view, and never choose between conflicting table/equation values.
    for name, body in assignments.items():
        value = _parameter_setting(name, body)
        if value is None:
            if name in parameters:
                conflicting.add(name)
            continue
        if name in unresolved:
            conflicting.add(name)
        if name in parameters and parameters[name] != value:
            conflicting.add(name)
        else:
            parameters[name] = value
    if conflicting:
        multi = True
        for name in conflicting:
            parameters.pop(name, None)
        warnings.append('Conflicting equation/table bindings; scalar substitutions disabled.')
    if duplicate:
        multi = True
        warnings.append('Repeated definitions may be scenario-specific; scalar substitutions disabled: ' + ', '.join(sorted(duplicate)))
    polynomials, structures, symbolic = {}, {}, {}
    work_budget = [4000]
    if not multi:
        for name, body in assignments.items():
            component = roles.get(name, name)
            for bindings, destination in (({k: _symbol(k) for k in parameters}, symbolic), (parameters, polynomials)):
                try:
                    poly = _Parser(body, bindings, roles, functions, budget=work_budget).parse()
                    # Keep undeclared noise names. Only a uniquely declared noise
                    # role may be separated; its law/independence remain unknown.
                    deterministic = {m: v for m, v in poly.items()
                                     if not (m == (('role:NOISE', 1),) and v == 1)}
                    destination[component] = _serial(deterministic)
                    if destination is polynomials:
                        structures[component] = tuple(sorted(deterministic))
                except (Unsupported, RecursionError, ValueError, ZeroDivisionError) as exc:
                    warnings.append('Scalar parsing unknown for ' + name + ': ' + str(exc)[:100])
    if not polynomials:
        warnings.append('No supported scalar assignment comparison; literal evidence remains available.')
    return dict(_mechanism_analysis=True, formula_blocks=formulas, parameters={k: str(v) for k, v in parameters.items()},
                roles=roles, polynomials=polynomials, symbolic_polynomials=symbolic, structures=structures, distributions=distributions,
                core={k: normalize(fields.get(k, '')) for k in CORE}, scope='multiple/unknown' if multi else 'single/unspecified',
                warnings=list(dict.fromkeys(warnings)))


def _expression(serial):
    terms = []
    for monomial, value in serial:
        symbols = '*'.join(name.replace('role:', 'role/') + (f'^{power}' if power != 1 else '') for name, power in monomial)
        terms.append(value + ('*' + symbols if symbols else ''))
    return ' + '.join(terms) or '0'


def compare_mechanisms(a, b):
    """Return advisory evidence and component states, accepting proposals or analyses."""
    a, b = analyze(a), analyze(b)
    if a.get('scenarios') or b.get('scenarios'):
        evidence, components, warnings = [], [], []
        for an, av in a.get('scenarios', {'unscoped': a}).items():
            for bn, bv in b.get('scenarios', {'unscoped': b}).items():
                result = compare_mechanisms(av, bv)
                label = f'{an} vs {bn}: '
                evidence.extend(label + e for e in result['evidence'])
                components.extend(dict(c, name=label + c['name']) for c in result['components'])
                warnings.extend(result['warnings'])
        return dict(candidate=bool(evidence), evidence=evidence, components=components,
                    warnings=list(dict.fromkeys(warnings + a['warnings'] + b['warnings'])))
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
    bindings_a, bindings_b = a['parameters'], b['parameters']
    components.append(dict(name='Parameter bindings',
                           status='unknown' if not bindings_a and not bindings_b else 'match' if bindings_a == bindings_b else 'different',
                           detail='Proposed: ' + str(bindings_a) + '; existing: ' + str(bindings_b)))
    for key in sorted(set(a.get('symbolic_polynomials', {})) | set(b.get('symbolic_polynomials', {}))):
        x, y = a.get('symbolic_polynomials', {}).get(key), b.get('symbolic_polynomials', {}).get(key)
        components.append(dict(name='Before parameter binding: ' + key,
                               status='unknown' if x is None or y is None else 'match' if x == y else 'different',
                               detail='Proposed: ' + (_expression(x) if x is not None else 'unparsed') +
                               '; existing: ' + (_expression(y) if y is not None else 'unparsed')))
        if x and x == y and any(m for m, _ in x):
            evidence.append('Symbolic scalar expression agrees before parameter binding: ' + key)
    for key in sorted(set(a['polynomials']) | set(b['polynomials'])):
        x, y = a['polynomials'].get(key), b['polynomials'].get(key)
        if x is None or y is None:
            status, detail = 'unknown', 'Supported scalar expression is missing on one side.'
        elif x == y:
            status, detail = 'match', 'Deterministic scalar projection agrees with coefficients preserved; only explicitly declared additive noise may be excluded and its law remains separate.'
            if x and any(monomial for monomial, coefficient in x):
                evidence.append('Deterministic scalar projection agreement for ' + key + ': ' + _expression(x))
        elif a['structures'][key] == b['structures'][key]:
            status, detail = 'different', 'Polynomial monomial structure agrees, but numerical coefficients differ.'
            if any(m for m, _ in x):
                evidence.append('Structure-only candidate for ' + key + '; coefficient values differ: ' + _expression(x) + ' versus ' + _expression(y))
        else:
            status, detail = 'different', 'Supported polynomial terms or exponents differ.'
        detail += ' After parameter binding — proposed: ' + (_expression(x) if x is not None else 'unparsed') + '; existing: ' + (_expression(y) if y is not None else 'unparsed')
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
