import sys


class Phase:

  def __init__(self, pid, q, w, W, r, e, ew, p, pw):
    self.id = pid
    self.q = q
    self.w = 0 if q == 0 else w
    self.W = W
    self.r = r
    self.e = e
    self.ew = 0 if e == 0 else ew
    self.p = p
    self.pw = 0 if p == 0 else pw


def select_phase(phases, P, Q, B, prev_id):
  # 1. Emergency priority
  emerg_candidates = [ph for ph in phases if ph.e > 0]
  if emerg_candidates:
    emerg_candidates.sort(key=lambda ph: (-ph.ew, ph.id))
    return emerg_candidates[0]

  # 2. Pedestrian priority
  ped_candidates = [ph for ph in phases if ph.p > 0 and ph.pw >= P]
  if ped_candidates:
    ped_candidates.sort(key=lambda ph: (-ph.pw, ph.id))
    return ped_candidates[0]

  # 3. Maximum vehicle waiting time
  max_wait_candidates = [ph for ph in phases if ph.q >= 1 and ph.w >= ph.W]
  if max_wait_candidates:
    max_wait_candidates.sort(key=lambda ph: (-ph.w, ph.id))
    return max_wait_candidates[0]

  # 4. Congestion-aware selection
  any_reg = any(ph.q > 0 for ph in phases)
  any_emg = any(ph.e > 0 for ph in phases)

  if any_reg:
    candidates = [ph for ph in phases if ph.q >= 1]
    other_reg_exists = any(ph.q >= 1 and ph.id != prev_id for ph in phases)
    if prev_id != 0 and other_reg_exists:
      candidates = [ph for ph in candidates if ph.id != prev_id]
  elif any_emg:
    candidates = [ph for ph in phases if ph.e > 0]
  else:
    candidates = [ph for ph in phases if ph.p > 0]

  def score(ph):
    bonus = B if ph.q >= Q else 0
    return (2 * ph.q) + ph.w + bonus

  candidates.sort(key=lambda ph: (-score(ph), ph.id))
  return candidates[0]


def compute_green_duration(ph, gmin, gmax, C):
  if ph.q == 0:
    base = gmin
  else:
    base = (ph.q + ph.r - 1) // ph.r
    base = max(gmin, min(gmax, base))

  if ph.p > 0:
    return min(gmax, base + C)
  return base


def solve():
  data = sys.stdin.read().split()
  if not data:
    return

  it = iter(data)
  N = int(next(it))
  Gmin = int(next(it))
  Gmax = int(next(it))
  P = int(next(it))
  Q = int(next(it))
  B = int(next(it))
  C = int(next(it))
  prev_id = int(next(it))

  phases = []
  for idx in range(1, N + 1):
    q = int(next(it))
    w = int(next(it))
    W = int(next(it))
    r = int(next(it))
    e = int(next(it))
    ew = int(next(it))
    p = int(next(it))
    pw = int(next(it))
    phases.append(Phase(idx, q, w, W, r, e, ew, p, pw))

  total_time = 0

  while any(ph.q > 0 or ph.e > 0 or ph.p > 0 for ph in phases):
    selected = select_phase(phases, P, Q, B, prev_id)
    duration = compute_green_duration(selected, Gmin, Gmax, C)
    rem = duration

    # 1. Emergency vehicle service (0 green time consumed)
    if selected.e > 0:
      selected.e = 0
      selected.ew = 0

    # 2. Pedestrian service (consumes C units of green time)
    if rem > 0 and selected.p > 0 and rem >= C:
      rem -= C
      selected.p = 0
      selected.pw = 0

    # 3. Regular vehicle service
    if rem > 0 and selected.q > 0:
      served = min(selected.q, rem * selected.r)
      selected.q -= served
      if selected.q == 0:
        selected.w = 0

    # Advance clock and update waiting times for all phases
    total_time += duration
    for ph in phases:
      if ph.q > 0:
        ph.w += duration
      else:
        ph.w = 0

      if ph.e > 0:
        ph.ew += duration
      else:
        ph.ew = 0

      if ph.p > 0:
        ph.pw += duration
      else:
        ph.pw = 0

    prev_id = selected.id

  sys.stdout.write(str(total_time))


if __name__ == "__main__":
  solve()