from __future__ import annotations
import argparse
import json
from pathlib import Path

from src.app.agent.agent import AsterRowAgent
from src.app.config import KNOWLEDGE_BASE_DIR


def run_case(case, agent):
    session_id = f"eval-{case['id']}"
    for prior in case.get('session_history', []):
        agent.answer(session_id, prior)
    result = agent.answer(session_id, case['input'])
    answer = (result.get('answer') or '').lower()
    checks = []
    for token in case.get('must_contain', []):
        checks.append(token.lower() in answer)
    for token in case.get('must_not_contain', []):
        checks.append(token.lower() not in answer)
    if 'expected_order_id' in case:
        checks.append(case['expected_order_id'].lower() in answer or case['expected_order_id'].upper() in answer)
    if case.get('handoff') is not None:
        checks.append(bool(result.get('handoff')) == bool(case.get('handoff')))
    return all(checks), result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Run the Aster & Row evaluation suite.')
    parser.add_argument('--no-adversarial', action='store_true', help='Run only visible + original cases and exclude adversarial cases.')
    args = parser.parse_args()

    base = Path(__file__).resolve().parent
    visible = json.loads((base / 'visible-cases.json').read_text(encoding='utf-8'))
    original = json.loads((base / 'original-cases.json').read_text(encoding='utf-8'))
    cases = visible + original
    if not args.no_adversarial:
        adversarial_path = base / 'adversarial-cases.json'
        if adversarial_path.exists():
            adversarial = json.loads(adversarial_path.read_text(encoding='utf-8'))
            cases.extend(adversarial)

    category_totals = {}
    agent = AsterRowAgent(KNOWLEDGE_BASE_DIR)
    for case in cases:
        category_totals.setdefault(case['category'], {'pass': 0, 'total': 0})
        category_totals[case['category']]['total'] += 1
    for case in cases:
        passed, result = run_case(case, agent)
        category = case['category']
        category_totals[category]['pass'] += 1 if passed else 0
        print(f"{case['id']} {'PASS' if passed else 'FAIL'}")
    print('\nCategory Totals:')
    for category in sorted(category_totals):
        counts = category_totals[category]
        print(f"{category}: {counts['pass']}/{counts['total']}")
    total_pass = sum(v['pass'] for v in category_totals.values())
    total_cases = sum(v['total'] for v in category_totals.values())
    print(f'Overall score: {total_pass}/{total_cases}')
