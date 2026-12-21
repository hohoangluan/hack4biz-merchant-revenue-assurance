"""One synthetic case at a time. This reader does not access the answer key or arm labels."""
import argparse
import json
from pathlib import Path
import sys
from time import perf_counter_ns

WORK = Path(__file__).resolve().parents[2] / '.cache' / 'accountant-timing'


def snapshot(task, index, total):
    return (f"Hồ sơ {index+1}/{total} · {task['order']} · {task['status']} · "
            f"Giá trị ban đầu {task['payable']} đ · Hết ân hạn {task['grace']} · Chốt 02/12/2026\n"
            + task['text'] + '\nMã chứng từ có thể mở: ' + ', '.join(dict(task['docs'])))


def step(folder, letter, command, clock=perf_counter_ns):
    arrived = clock()
    file = folder / f'answers-{letter}.json'
    tasks = json.loads((folder / f'packet-{letter}.json').read_text(encoding='utf8'))
    if not file.exists():
        if command != ['start']:
            raise ValueError('Dùng start để bắt đầu.')
        state = dict(form=letter, rows=[], opened={}, attempts=0, started_ns=clock())
    else:
        state = json.loads(file.read_text(encoding='utf8'))
        if command == ['start']:
            raise ValueError('Đã bắt đầu. Dùng show để xem lại, đồng hồ vẫn chạy.')
    index = len(state['rows'])
    if index == len(tasks):
        return 'Đã ghi đủ hồ sơ.'
    task = tasks[index]
    docs = dict(task['docs'])
    if command == ['start'] or command == ['show']:
        message = snapshot(task, index, len(tasks))
    elif len(command) == 2 and command[0] == 'open':
        ref = command[1]
        if ref not in docs:
            raise ValueError('Mã không có trong hồ sơ.')
        elapsed = (arrived - state['started_ns']) / 1e9
        state['opened'].setdefault(ref, elapsed)
        state['attempts'] += 1
        message = ref + '\n' + docs[ref]
    elif len(command) == 4 and command[0] == 'submit':
        _, action, amount, proof = command
        if action not in ('claim', 'refund', 'wait', 'clear', 'verify') or not amount.isdecimal():
            raise ValueError('Dùng submit <action> <số nguyên đồng> <mã chứng từ>.')
        if proof not in state['opened']:
            raise ValueError('Cần mở chứng từ đã chọn trước khi nộp.')
        state['rows'].append(dict(order=task['order'], action=action, amount=int(amount), proof=proof,
                                  seconds=(arrived - state['started_ns']) / 1e9, opened=state['opened'],
                                  requests=state['attempts']))
        index += 1
        message = snapshot(tasks[index], index, len(tasks)) if index < len(tasks) else 'Đã ghi đủ hồ sơ.'
        state.update(opened={}, attempts=0, started_ns=clock())
    else:
        raise ValueError('Lệnh hợp lệ: start, show, open <mã>, submit <action> <đồng> <mã>.')
    file.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf8')
    return message


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder', type=Path, default=WORK)
    parser.add_argument('letter', choices=['A', 'B', 'C', 'D'])
    parser.add_argument('command', nargs='+')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf8')
    try:
        print(step(args.folder, args.letter, args.command))
    except ValueError as exc:
        parser.error(str(exc))
