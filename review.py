#!/usr/bin/env python3
"""Review ledger + publishing gate for the 3-agent YouTube team.

Agent 1 (creator, the main Claude session) drives this CLI.
Agent 2 (script & entertainment reviewer) and Agent 3 (video, audio & editing
reviewer) are separate cloud sessions; their JSON verdicts are recorded here.

Nothing is publishable unless `gate` passes:
  * latest script review  = APPROVE, made on the CURRENT script hash
  * latest video review   = APPROVE, made on the CURRENT sha256 of every file
  * no open critical issue from either reviewer
Missing, stale, malformed or failed reviews all count as NOT approved.

Ledger layout:  ledger/<slug>/project.json
                ledger/<slug>/rounds/<NN>_<stage>_{request,report}.json
                ledger/<slug>/REPORT.md        (regenerated on every change)
"""
import hashlib, json, os, sys, time, glob, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(HERE, 'ledger')
STAGES = ('script', 'video')
SCORE_KEYS = {'script': ('script', 'humour', 'engagement'),
              'video': ('visual', 'audio', 'editing')}
MIN_SCORE = 7          # a reviewer may not APPROVE with any score below this


def now():
    return time.strftime('%Y-%m-%dT%H:%M:%S%z')


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def pdir(slug):
    return os.path.join(LEDGER, slug)


def load(slug):
    p = os.path.join(pdir(slug), 'project.json')
    if not os.path.exists(p):
        sys.exit(f'no project {slug!r}; run: review.py new {slug} --title ...')
    return json.load(open(p))


def save(slug, P):
    os.makedirs(os.path.join(pdir(slug), 'rounds'), exist_ok=True)
    tmp = os.path.join(pdir(slug), 'project.json.tmp')
    json.dump(P, open(tmp, 'w'), indent=1, ensure_ascii=False)
    os.replace(tmp, os.path.join(pdir(slug), 'project.json'))
    write_report(slug, P)


def script_hash(P):
    return sha256(P['script_file'])


def file_hashes(P):
    return {u: sha256(p) for u, p in P.get('files', {}).items() if os.path.exists(p)}


# ----------------------------------------------------------------- commands
def cmd_new(slug, title, script_file, kind='series'):
    if os.path.exists(os.path.join(pdir(slug), 'project.json')):
        sys.exit('project exists')
    P = dict(slug=slug, title=title, kind=kind, created=now(),
             script_file=os.path.abspath(script_file), files={}, titles=[],
             rounds=[], issues=[])
    save(slug, P)
    print('created', slug)


def cmd_files(slug, pairs):
    """Register the exact files that will be published: url=localpath ..."""
    P = load(slug)
    for pr in pairs:
        u, p = pr.split('=', 1)
        P['files'][u] = os.path.abspath(p)
    save(slug, P)
    print('files:', len(P['files']))


def cmd_titles(slug, titles):
    P = load(slug)
    P['titles'] = list(titles)
    save(slug, P)


def cmd_submit(slug, stage, note=''):
    """Open a review round. Records what is being reviewed (hashes)."""
    assert stage in STAGES
    P = load(slug)
    n = len(P['rounds']) + 1
    r = dict(n=n, stage=stage, opened=now(), note=note, status='PENDING')
    if stage == 'script':
        r['script_sha'] = script_hash(P)
    else:
        if not P['files']:
            sys.exit('register files first (review.py files)')
        r['file_sha'] = file_hashes(P)
        r['script_sha'] = script_hash(P)   # the script version this video was built from
        if len(r['file_sha']) != len(P['files']):
            sys.exit('a registered file is missing on disk')
    P['rounds'].append(r)
    save(slug, P)
    print(json.dumps(dict(round=n, stage=stage)))


def _valid_report(stage, rep, floor=None):
    errs = []
    if rep.get('verdict') not in ('APPROVE', 'REJECT'):
        errs.append('verdict must be APPROVE or REJECT')
    sc = rep.get('scores', {})
    for k in SCORE_KEYS[stage]:
        v = sc.get(k)
        if not isinstance(v, (int, float)) or not 0 <= v <= 10:
            errs.append(f'score {k} missing or not 0-10')
    for i, it in enumerate(rep.get('issues', [])):
        for k in ('id', 'severity', 'where', 'problem', 'why', 'fix'):
            if not it.get(k):
                errs.append(f'issue {i} missing {k}')
        if it.get('severity') not in ('critical', 'major', 'minor'):
            errs.append(f'issue {i} severity must be critical/major/minor')
    if rep.get('verdict') == 'APPROVE':
        if any(it.get('severity') == 'critical' for it in rep.get('issues', [])):
            errs.append('cannot APPROVE with a critical issue open')
        low = [k for k in SCORE_KEYS[stage] if isinstance(sc.get(k), (int, float)) and sc[k] < (floor or MIN_SCORE)]
        if low:
            errs.append(f'cannot APPROVE with scores below {floor or MIN_SCORE}: {low}')
    return errs


def cmd_record(slug, round_n, report_path):
    """Record a reviewer's JSON report for an open round."""
    P = load(slug)
    r = next((x for x in P['rounds'] if x['n'] == int(round_n)), None)
    if not r:
        sys.exit('no such round')
    if r['status'] != 'PENDING':
        sys.exit(f'round {round_n} already {r["status"]}')
    raw = open(report_path).read()
    try:
        rep = json.loads(raw)
    except Exception as e:
        r['status'] = 'FAILED'
        r['error'] = f'unparseable report: {e}'
        save(slug, P)
        sys.exit(r['error'])
    errs = _valid_report(r['stage'], rep, P.get('min_score'))
    if errs:
        r['status'] = 'FAILED'
        r['error'] = '; '.join(errs)
        save(slug, P)
        sys.exit('report rejected (round FAILED, counts as not approved): ' + r['error'])
    r['status'] = rep['verdict']
    r['closed'] = now()
    r['scores'] = rep['scores']
    r['summary'] = rep.get('summary', '')
    r['reviewer'] = rep.get('reviewer', '')
    json.dump(rep, open(os.path.join(pdir(slug), 'rounds', f'{r["n"]:02d}_{r["stage"]}_report.json'), 'w'), indent=1, ensure_ascii=False)
    for it in rep.get('issues', []):
        P['issues'].append(dict(it, stage=r['stage'], round=r['n'], status='open', resolution=''))
    for iid in rep.get('verified_fixed', []):
        for it in P['issues']:
            if it['id'] == iid and it['stage'] == r['stage'] and it['status'] == 'done':
                it['status'] = 'verified'
    for iid in rep.get('reopened', []):
        for it in P['issues']:
            if it['id'] == iid and it['stage'] == r['stage']:
                it['status'] = 'open'
    save(slug, P)
    print(r['status'], 'scores', r['scores'])


def cmd_fail(slug, round_n, reason):
    """Mark a round failed (reviewer unavailable / timed out). Never approval."""
    P = load(slug)
    r = next(x for x in P['rounds'] if x['n'] == int(round_n))
    if r['status'] == 'PENDING':
        r['status'] = 'FAILED'
        r['error'] = reason
        r['closed'] = now()
        save(slug, P)
    print(r['status'])


def cmd_done(slug, issue_id, stage, note):
    """Creator marks an issue fixed (reviewer must verify in the next round)."""
    P = load(slug)
    hit = [it for it in P['issues'] if it['id'] == issue_id and it['stage'] == stage and it['status'] == 'open']
    if not hit:
        sys.exit('no open issue ' + issue_id)
    for it in hit:
        it['status'] = 'done'
        it['resolution'] = note
    save(slug, P)


def latest(P, stage):
    rs = [r for r in P['rounds'] if r['stage'] == stage and r['status'] != 'PENDING']
    return rs[-1] if rs else None


def gate(P):
    """Return (ok, reasons)."""
    why = []
    s = latest(P, 'script')
    if not s or s['status'] != 'APPROVE':
        why.append('script: no APPROVE' + (f' (latest {s["status"]})' if s else ''))
    elif s['script_sha'] != script_hash(P):
        why.append('script: changed since approval -> needs re-review')
    for nm, r in (('script', s), ('video', latest(P, 'video'))):      # a project can ask for more than the usual lowest score
        low = [k for k, x in ((r or {}).get('scores') or {}).items() if x < (P.get('min_score') or 0)]
        if low:
            why.append(f"{nm}: scores below {P['min_score']}: {low}")
    pend = [r['n'] for r in P['rounds'] if r['status'] == 'PENDING']
    if pend:
        why.append(f'rounds still pending: {pend}')
    v = latest(P, 'video')
    if not v or v['status'] != 'APPROVE':
        why.append('video: no APPROVE' + (f' (latest {v["status"]})' if v else ''))
    else:
        cur = file_hashes(P)
        if cur != v['file_sha'] or set(cur) != set(P['files']):
            why.append('video: files changed or added since approval -> needs re-review')
    if s and v and s['status'] == v['status'] == 'APPROVE':
        # the approved video must be built from the approved script version
        if v.get('script_sha') != s['script_sha']:
            why.append('video: built from a different script version than the approved one -> needs re-review')
    crit = [it['id'] for it in P['issues'] if it['severity'] == 'critical' and it['status'] not in ('verified',)]
    if crit:
        why.append(f'critical issues not verified fixed: {crit}')
    return (not why), why


def cmd_gate(slug):
    P = load(slug)
    ok, why = gate(P)
    print('GATE OPEN - publishing allowed' if ok else 'GATE CLOSED:\n  - ' + '\n  - '.join(why))
    sys.exit(0 if ok else 1)


# ----------------------------------------------------------------- hook
def _norm_url(u):
    return urllib.parse.unquote((u or '').strip())


def cmd_hook():
    """PreToolUse hook for Buffer posting tools. Fail closed on anything odd."""
    def deny(msg):
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                                                 'permissionDecisionReason': 'REVIEW GATE: ' + msg}}))
        sys.exit(0)
    try:
        ev = json.load(sys.stdin)
    except Exception:
        deny('could not read hook input')
    tool = ev.get('tool_name', '')
    ti = ev.get('tool_input', {}) or {}
    if tool.endswith('edit_post'):
        # reschedule-only edits (mode/dueAt) are allowed; content or media changes must pass the gate
        changing = [k for k in ('assets', 'text', 'metadata', 'saveToDraft', 'draftId', 'ideaId') if k in ti]
        if not changing and ti.get('mode') != 'shareNow':
            sys.exit(0)
    if ti.get('saveToDraft'):
        sys.exit(0)   # drafts never publish
    urls = []
    for a in ti.get('assets', []) or []:
        for kind in ('video', 'image'):
            if kind in a and a[kind].get('url'):
                urls.append(_norm_url(a[kind]['url']))
    if not urls:
        deny('post has no video/image url to check against an approved review; publish only reviewed files')
    projects = []
    for pj in glob.glob(os.path.join(LEDGER, '*', 'project.json')):
        try:
            projects.append(json.load(open(pj)))
        except Exception:
            pass
    for u in urls:
        owner = [P for P in projects if u in {_norm_url(x) for x in P.get('files', {})}]
        if not owner:
            deny(f'{u} is not registered in any review project')
        P = owner[0]
        ok, why = gate(P)
        if not ok:
            deny(f'project {P["slug"]} not approved: ' + '; '.join(why))
    sys.exit(0)


# ----------------------------------------------------------------- report
def write_report(slug, P):
    L = [f'# Review report: {P["title"]}', '', f'Project `{slug}` · created {P["created"]}', '']
    ok, why = gate(P) if os.path.exists(P['script_file']) else (False, ['script file missing'])
    L += ['## Final approval status', '', ('**APPROVED: publishing allowed**' if ok else '**BLOCKED**'), '']
    if not ok:
        L += [f'- {w}' for w in why] + ['']
    s, v = latest(P, 'script'), latest(P, 'video')
    def sc(r, k):
        return f'{r["scores"][k]}/10' if r and r.get('scores') else 'n/a'
    L += ['## Scores (latest completed round)', '', '| | score |', '|---|---|',
          f'| Script | {sc(s, "script")} |', f'| Humour | {sc(s, "humour")} |', f'| Engagement | {sc(s, "engagement")} |',
          f'| Visual quality | {sc(v, "visual")} |', f'| Audio quality | {sc(v, "audio")} |', f'| Editing | {sc(v, "editing")} |', '']
    L += ['## Rounds', '', '| # | stage | opened | status | scores | note |', '|---|---|---|---|---|---|']
    for r in P['rounds']:
        scs = ', '.join(f'{k} {x}' for k, x in (r.get('scores') or {}).items())
        L.append(f'| {r["n"]} | {r["stage"]} | {r["opened"]} | {r["status"]} | {scs} | {r.get("note","")} {r.get("error","")} |')
    L += ['', '## Problems discovered / changes requested', '']
    for it in P['issues']:
        L.append(f'- **[{it["stage"]} r{it["round"]} {it["id"]}] {it["severity"].upper()}** at {it["where"]}: {it["problem"]}  ')
        L.append(f'  why: {it["why"]}  ')
        L.append(f'  fix requested: {it["fix"]}  ')
        L.append(f'  status: **{it["status"]}**' + (f', change made: {it["resolution"]}' if it.get('resolution') else ''))
    if not P['issues']:
        L.append('_none yet_')
    L += ['', '## Changes completed', '']
    done = [it for it in P['issues'] if it['status'] in ('done', 'verified')]
    L += [f'- {it["id"]} ({it["status"]}): {it["resolution"]}' for it in done] or ['_none yet_']
    open(os.path.join(pdir(slug), 'REPORT.md'), 'w').write('\n'.join(L) + '\n')


def cmd_history():
    """All projects, for tracking improvement over time."""
    print('| project | title | rounds | script | humour | engagement | visual | audio | editing | gate |')
    print('|---|---|---|---|---|---|---|---|---|---|')
    for pj in sorted(glob.glob(os.path.join(LEDGER, '*', 'project.json'))):
        P = json.load(open(pj))
        s, v = latest(P, 'script'), latest(P, 'video')
        g = lambda r, k: (r or {}).get('scores', {}).get(k, '-') if r else '-'
        ok, _ = gate(P)
        print(f'| {P["slug"]} | {P["title"]} | {len(P["rounds"])} | {g(s,"script")} | {g(s,"humour")} | {g(s,"engagement")} | '
              f'{g(v,"visual")} | {g(v,"audio")} | {g(v,"editing")} | {"OPEN" if ok else "closed"} |')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    c = a[0]
    if c == 'new':
        title = a[a.index('--title') + 1]
        script = a[a.index('--script') + 1]
        cmd_new(a[1], title, script)
    elif c == 'files':
        cmd_files(a[1], a[2:])
    elif c == 'titles':
        cmd_titles(a[1], a[2:])
    elif c == 'submit':
        cmd_submit(a[1], a[2], ' '.join(a[3:]))
    elif c == 'record':
        cmd_record(a[1], a[2], a[3])
    elif c == 'fail':
        cmd_fail(a[1], a[2], ' '.join(a[3:]))
    elif c == 'done':
        cmd_done(a[1], a[2], a[3], ' '.join(a[4:]))
    elif c == 'gate':
        cmd_gate(a[1])
    elif c == 'hook':
        cmd_hook()
    elif c == 'history':
        cmd_history()
    else:
        sys.exit(__doc__)
