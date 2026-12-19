"""A presentation choice has no authority over the decision or its facts."""
from dataclasses import replace

from .schema import check_schema

VERSION = 'board.v1'
CASE = ('owner', 'timing', 'approval', 'evidence')
CHANNEL = ('exposure', 'matching', 'fees')
CASE_TEMPLATES = {'claim': 'claim', 'refund': 'refund', 'wait_and_recheck': 'wait',
             'request_data': 'evidence', 'book_correction': 'books', 'no_action': 'monitor',
             'chargeback_response': 'response'}
CHANNEL_TEMPLATES = {'keep': 'keep', 'process_change': 'trial',
             'change_provider': 'compare', 'add': 'add', 'drop': 'drop'}


def board_prompt(prompt, *, channel=False):
    fields = CHANNEL if channel else CASE
    templates = CHANNEL_TEMPLATES if channel else CASE_TEMPLATES
    mapping = ', '.join(f'{k} -> {v}' for k, v in templates.items())
    ref = ('Use [] for refs. Each block refers to the selected focus metrics.' if channel else
           'Choose up to two exact source_records keys for refs, most useful first.')
    return replace(prompt, system=prompt.system + f"""

## Additional JSON field {VERSION}
Include "board" with only template, wording, emphasis, blocks, refs.
Select template by {'decision' if channel else 'action_kind'}: {mapping}.
Use wording "direct" for an action headline or "cautious" for a verification-first headline.
Order the following fact references as an array of strings in blocks: {', '.join(fields)}.
Select one of those strings as emphasis. {ref}
Use only these IDs, never enter values, labels, names, markup or links in the board.
""")


def checked_board(raw, choice, source, *, records=None):
    """Validate separately so a bad layout cannot discard a verified option."""
    fields = CHANNEL if records is None else CASE
    template = (CHANNEL_TEMPLATES if records is None else CASE_TEMPLATES)[choice]
    block = dict(type='string', enum=list(fields))
    schema = dict(type='object', additionalProperties=False,
                  required=['template', 'wording', 'emphasis', 'blocks', 'refs'],
                  properties=dict(template=dict(const=template),
                                  wording=dict(enum=['direct', 'cautious']), emphasis=block,
                                  blocks=dict(type='array', minItems=1, maxItems=len(fields), items=block),
                                  refs=dict(type='array', maxItems=2, items=dict(type='string'))))
    default = dict(template=template, wording='direct', blocks=list(fields), emphasis=fields[0], refs=[])
    if source != 'ai':
        return default, 'rules'
    if not check_schema(raw, schema):
        return default, 'invalid_layout' if raw is not None else 'omitted'
    if any(key not in (records or {}) for key in raw['refs']):
        return default, 'unknown_reference'
    return dict(raw, blocks=list(dict.fromkeys([*raw['blocks'], *fields])),
                refs=list(dict.fromkeys(raw['refs']))), 'accepted'
