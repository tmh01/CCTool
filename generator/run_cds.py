"""Portable CDs-only entry point; see README_优化说明.md."""
import argparse
import contextlib
import json
from pathlib import Path
import time
from unittest.mock import patch

import tool
from lts import LTS


def main():
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description='Generate CDs with the optimized exact algorithm.')
    parser.add_argument('--chor', type=Path, default=root / 'examples' / 'CHOR1.xml')
    parser.add_argument('--impl', type=Path, default=root / 'examples' / 'IMPL1.xml')
    parser.add_argument('--output', type=Path, default=Path('CDs.json'))
    parser.add_argument('--render', action='store_true', help='Render and open intermediate graphs (requires Graphviz).')
    args = parser.parse_args()
    started = time.perf_counter()
    # The legacy preparation phase prints diagnostics; retain those in a log.
    with open('cd_generation.log', 'w', encoding='utf-8') as log:
        drawing = contextlib.nullcontext() if args.render else patch.object(LTS, 'lts_to_dot_name')
        with drawing, contextlib.redirect_stdout(log):
            chor = tool.chu.gen_CHOR_ig_lts(str(args.chor))
            nets = tool.ng.gen_nets(str(args.impl))
            comp = tool.cbpu.get_compose_net(nets)
            _, _, _, marking_map, kernel = tool.gen_abstract_kernel_adv(chor, nets, nets, [])
            unstable = tool.get_unstable_tasks(comp, marking_map, kernel)
            cd_start = time.perf_counter()
            cds = tool.gen_CDs(nets, kernel, unstable, render=args.render)
            cd_seconds = time.perf_counter() - cd_start
    data = [{'start': cd.start, 'ends': cd.ends, 'states': cd.states,
             'transitions': [t.get_infor() for t in cd.trans]} for cd in cds]
    args.output.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    print('CDs: {}; gen_CDs: {:.6f}s; total: {:.6f}s; output: {}'.format(
        len(cds), cd_seconds, time.perf_counter() - started, args.output.resolve()))


if __name__ == '__main__':
    main()
