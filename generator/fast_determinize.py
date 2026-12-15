"""Exact tau-closure subset construction using SCCs and integer bitsets.

No recursion, global caches, third-party dependencies, or approximation.
The worst-case number of reachable subsets remains exponential.
"""
from collections import deque


def determinize(lts, flag, state_class):
    from lts import LTS, Tran

    states = list(lts.states)
    indices = {state: i for i, state in enumerate(states)}
    count = len(states)
    tau = [[] for _ in states]
    reverse = [[] for _ in states]
    visible = [[] for _ in states]
    names = set()
    for edge in lts.trans:
        source, label, target = edge.get_infor()
        u, v = indices[source], indices[target]
        if label == 'tau':
            tau[u].append(v)
            reverse[v].append(u)
        else:
            visible[u].append((label, v))
            names.add(label)
    # Match the legacy label iteration order within the same Python process.
    ranks = {name: rank for rank, name in enumerate(names)}

    # Iterative Kosaraju: tau cycles share one closure, without recursion limits.
    visited = bytearray(count)
    finish = []
    for root in range(count):
        if visited[root]:
            continue
        visited[root] = 1
        stack = [(root, iter(tau[root]))]
        while stack:
            u, successors = stack[-1]
            v = next(successors, None)
            if v is None:
                finish.append(u)
                stack.pop()
            elif not visited[v]:
                visited[v] = 1
                stack.append((v, iter(tau[v])))

    component = [-1] * count
    masks = []
    for root in reversed(finish):
        if component[root] != -1:
            continue
        cid = len(masks)
        component[root] = cid
        stack = [root]
        mask = 0
        while stack:
            u = stack.pop()
            mask |= 1 << u
            for v in reverse[u]:
                if component[v] == -1:
                    component[v] = cid
                    stack.append(v)
        masks.append(mask)

    successors = [set() for _ in masks]
    indegrees = [0] * len(masks)
    for u, targets in enumerate(tau):
        source = component[u]
        for v in targets:
            target = component[v]
            if source != target and target not in successors[source]:
                successors[source].add(target)
                indegrees[target] += 1
    pending = deque(i for i, degree in enumerate(indegrees) if degree == 0)
    order = []
    while pending:
        cid = pending.popleft()
        order.append(cid)
        for target in successors[cid]:
            indegrees[target] -= 1
            if indegrees[target] == 0:
                pending.append(target)
    for cid in reversed(order):
        for target in successors[cid]:
            masks[cid] |= masks[target]

    # Precompute tau-closed destinations for each visible outgoing label.
    moves = []
    for edges in visible:
        by_label = {}
        for label, target in edges:
            by_label[label] = by_label.get(label, 0) | masks[component[target]]
        moves.append(by_label)

    end_mask = 0
    for end in lts.ends:
        if end in indices:
            end_mask |= 1 << indices[end]

    def members(mask):
        result = []
        while mask:
            bit = mask & -mask
            result.append(states[bit.bit_length() - 1])
            mask ^= bit
        return result

    initial = masks[component[indices[lts.start]]]
    initial_state = state_class('{}0'.format(flag), members(initial))
    result_states = [initial_state]
    result_ends = [initial_state] if initial & end_mask else []
    result_trans = []
    known = {initial: initial_state.id}
    pending = deque([initial])
    while pending:
        subset = pending.popleft()
        source_id = known[subset]
        targets = {}
        remaining = subset
        while remaining:
            bit = remaining & -remaining
            for label, destination in moves[bit.bit_length() - 1].items():
                targets[label] = targets.get(label, 0) | destination
            remaining ^= bit
        # Only visit enabled labels, rather than the entire global alphabet.
        for label in sorted(targets, key=ranks.__getitem__):
            destination = targets[label]
            target_id = known.get(destination)
            if target_id is None:
                target_id = '{}{}'.format(flag, len(result_states))
                known[destination] = target_id
                new_state = state_class(target_id, members(destination))
                result_states.append(new_state)
                if destination & end_mask:
                    result_ends.append(new_state)
                pending.append(destination)
            result_trans.append(Tran(source_id, label, target_id))
    return LTS(initial_state, result_ends, result_states, result_trans)
