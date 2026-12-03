#!/usr/bin/env python3
"""[exp-RP] Exact values from the rebuilt result files (results/) for the numbers of REPORT.md sections 2-5.

values(root) -> dict key -> (exact value(s), locator string). Read-only; CPU only; no model, no pipeline.
Formatting is done by the caller from the exact values (differences from exact values, never from rounded cells).
"""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import csv, math, os, re, sys

R = _AUDIT_ROOT


def rows(path):
    with open(path, newline='') as f:
        return list(csv.DictReader(f))


def pick(rs, **kw):
    out = [r for r in rs if all(str(r[k]) == str(v) for k, v in kw.items())]
    if len(out) != 1:
        raise KeyError(f'{kw}: {len(out)} rows')
    return out[0]


def values(base):
    res = os.path.join(base, 'results')
    V = {}
    f = lambda *p: os.path.join(res, *p)

    # --- scene decomposition (rep_decomp/decomp_smolvla.csv)
    d = rows(f('rep_decomp', 'decomp_smolvla.csv'))
    loc = 'rep_decomp/decomp_smolvla.csv stac_single deterministic'
    for q in ('0.25', '0.5'):
        for c in ('a', 'b', 'c', 'b-c', 'd', 'e', 'g'):
            r = pick(d, detector='stac_single', stat='deterministic', q=q if q == '0.25' else '0.5', contrast=c)
            V[f'decomp_stac_{q}_{c}'] = ((float(r['auroc']), float(r['init_lo']), float(r['init_hi'])), f'{loc} q {q} contrast {c} auroc [init]')
    # share of the above-chance part lost, five detectors (Paper A patch list rows 52/54)
    for q in ('0.25', '0.5'):
        shares = []
        for det, st in (('stac_single', 'deterministic'), ('full', 'seed_mean'), ('feat_only', 'seed_mean'),
                        ('safe_mlp', 'seed_mean'), ('safe_lstm', 'seed_mean')):
            a = float(pick(d, detector=det, stat=st, q=q, contrast='a')['auroc'])
            b = float(pick(d, detector=det, stat=st, q=q, contrast='b')['auroc'])
            shares.append(100 * (1 - (b - 50) / (a - 50)))
        V[f'share_lost_{q}'] = ((min(shares), max(shares)), f'rep_decomp/decomp_smolvla.csv q {q}: 1 − (b−50)/(a−50), five detectors (stac det; full, feat_only, safe_mlp, safe_lstm seed_mean)')
    bc = [float(pick(d, detector=det, stat='seed_mean', q='0.25', contrast='b-c')['auroc']) for det in ('full', 'feat_only', 'safe_mlp', 'safe_lstm')]
    V['probes_bc_025'] = ((min(bc), max(bc)), 'rep_decomp/decomp_smolvla.csv seed_mean q 0.25 contrast b-c: full, feat_only, safe_mlp, safe_lstm (min, max)')

    # --- matched pairs, probes against STAC (rep_probes/paired_diff.csv), released configurations
    p = rows(f('rep_probes', 'paired_diff.csv'))
    for det in ('full', 'safe_mlp', 'safe_lstm'):
        for q in ('0.25', '0.50'):
            r = pick(p, window=f'q={q}', detector=det, stat='seed_mean', fail_type='ALL')
            V[f'pd_{det}_{q}'] = ((100 * float(r['diff_vs_stac_single']), 100 * float(r['init_lo']), 100 * float(r['init_hi'])),
                                  f'rep_probes/paired_diff.csv {det} seed_mean q={q} ALL diff_vs_stac_single [init]')
            V[f'pd_npairs_{q}'] = (int(r['n_pairs']), f'rep_probes/paired_diff.csv q={q} n_pairs')
            V[f'pdtask_{det}_{q}'] = ((100 * float(r['task_lo']), 100 * float(r['task_hi'])), f'rep_probes/paired_diff.csv {det} seed_mean q={q} ALL [task_lo, task_hi]')

    # --- SAFE-MLP sweep (rep_probes_sweep)
    t = rows(f('rep_probes_sweep', 'test_results.csv'))
    for q in ('0.25', '0.50'):
        cand = [r for r in t if r['rule'] == 'S1' and r['level'] == 'global' and r['window'] in (f'q={q}', q, f'q={float(q)}')]
        if len(cand) != 1:
            raise KeyError(f'sweep S1 global {q}: {len(cand)} rows; windows {sorted(set(r["window"] for r in t))}')
        r = cand[0]
        V[f'sweep_S1_{q}'] = ((100 * float(r['diff']), 100 * float(r['diff_init_lo']), 100 * float(r['diff_init_hi'])),
                              f'rep_probes_sweep/test_results.csv rule S1 level global window {r["window"]}: diff [diff_init_lo, diff_init_hi]')
    a = rows(f('rep_probes_sweep', 'transparency_test_all_configs.csv'))
    for q in ('0.25', '0.50'):
        rr = [r for r in a if r['window'] in (f'q={q}', q, f'q={float(q)}')]
        diffs = [100 * float(r['diff']) for r in rr]
        V[f'sweep_all_{q}'] = ((len(rr), sum(x > 0 for x in diffs), max(diffs)), f'rep_probes_sweep/transparency_test_all_configs.csv window q={q}: n configs, n with diff > 0, max diff')

    # --- tube score (same-scene reference)
    tb = rows(f('rep_tube', 'matched_pairs_diff_vs_stac.csv'))
    for q in ('0.25', '0.50'):
        rr = [r for r in tb if r['score'] == 'tube_all_hold' and r['fail_type'] == 'ALL' and r['window'] in (f'q={q}', f'q={float(q)}')]
        if len(rr) != 1:
            raise KeyError(f'tube {q}: {len(rr)}')
        V[f'tube_{q}'] = (100 * float(rr[0]['diff']), f'rep_tube/matched_pairs_diff_vs_stac.csv tube_all_hold ALL window {rr[0]["window"]} diff')

    # --- replicates (rep/A1, A2)
    a1 = pick(rows(f('rep', 'A1_icc.csv')), task='pooled') if any(r['task'] == 'pooled' for r in rows(f('rep', 'A1_icc.csv'))) else None
    V['icc_smolvla'] = ((float(a1['icc_pair']), float(a1['icc_pair_init_lo']), float(a1['icc_pair_init_hi'])), 'rep/A1_icc.csv pooled icc_pair [init]')
    a2 = rows(f('rep', 'A2_reference_auroc.csv'))
    V['ref_m'] = (tuple(100 * float(pick(a2, score=f'E_m{m}')['auroc']) if any(r['score'] == f'E_m{m}' for r in a2) else
                        100 * float([r for r in a2 if r['score'] == 'E' and r['m'] == str(m)][0]['auroc']) for m in (1, 2, 4)),
                  'rep/A2_reference_auroc.csv E_m1, E_m2, E_m4 auroc')

    # --- displacement (perturb)
    s3 = rows(f('perturb', 'S3_different_noise.csv'))
    V['icc_cross'] = (tuple(float(pick(s3, level=str(l), group='pooled')['icc_cross']) for l in (0, 100, 1000, 3000, 10000)),
                      'perturb/S3_different_noise.csv pooled icc_cross at 0 / 100 / 1000 / 3000 / 10000 um')
    s4 = rows(f('perturb', 'S4_replicate_reference.csv'))
    V['s4_m1'] = (tuple(100 * float(pick(s4, level=str(l), m='1')['auroc']) for l in ('3 mm', '10 mm')), 'perturb/S4_replicate_reference.csv m = 1 at 3 mm / 10 mm auroc')
    s2 = rows(f('perturb', 'S2_same_noise.csv'))
    r = pick(s2, level_um='100')
    V['flip_01mm'] = ((100 * float(r['dis_vs_level0']), 100 * float(r['fresh_noise_level0_vs_s2_5'])), 'perturb/S2_same_noise.csv level 100 um: dis_vs_level0; fresh_noise_level0_vs_s2_5')
    V['flip_diff_01mm'] = ((100 * float(r['dis_minus_fresh']), 100 * float(r['dis_minus_fresh_init_lo']), 100 * float(r['dis_minus_fresh_init_hi'])),
                           'perturb/S2_same_noise.csv level 100 um: dis_minus_fresh [init]')
    ms = [x for x in rows(f('own', 'audit', 'metrics_summary.csv')) if x['benchmark'] == 'libero_spatial' and x['detector'] == 'task_prior'
          and x['protocol'] == 'seen' and x['n_fail'] not in ('', None)]
    nf_, ns_ = int(float(ms[0]['n_fail'])), int(float(ms[0]['n_succ']))
    V['spatial_gap'] = ((90 - 100 * ns_ / (nf_ + ns_), nf_, ns_), 'own/audit/metrics_summary.csv libero_spatial seen task_prior n_fail, n_succ: 90 (published) − success %')
    pm = rows(f('pre', 'main', 'metrics.csv'))
    V['pre_M6_M3plan'] = ((100 * float(pick(pm, subset='all', signal='b', model='M6')['auroc']), 100 * float(pick(pm, subset='all', signal='b', model='M3+plan')['auroc'])),
                          'pre/main/metrics.csv subset all signal b: M6 (chosen by inner CV); M3+plan (best after the fact) auroc')

    # --- pi0.5
    ep = [r for r in rows(f('rep_pi05', 'episodes.csv')) if r['group'] == 'campaign']  # campaign 6 (1,500); 22 validation rows excluded
    n = len(ep); nf = sum(int(r['fail']) for r in ep)
    V['pi05_n_fail'] = ((n, nf, 100 * (1 - nf / n)), 'rep_pi05/episodes.csv group campaign: episodes, failures, success rate')
    a1p = pick(rows(f('rep_pi05', 'campaign_A1_icc.csv')), task='pooled')
    V['icc_pi05'] = ((float(a1p['icc_pair']), float(a1p['icc_pair_init_lo']), float(a1p['icc_pair_init_hi'])), 'rep_pi05/campaign_A1_icc.csv pooled icc_pair [init]')
    a2p = rows(f('rep_pi05', 'campaign_A2_reference_auroc.csv'))
    r = [x for x in a2p if x['score'] in ('E_m1',) or (x['score'] == 'E' and x['m'] == '1')][0]
    V['pi05_ref_m1'] = (100 * float(r['auroc']), 'rep_pi05/campaign_A2_reference_auroc.csv E_m1 auroc')
    a4p = rows(f('rep_pi05', 'campaign_A4_matched_pairs.csv'))
    for q in ('0.25', '0.50'):
        r = pick(a4p, detector='stac_single', window=f'q={q}', fail_type='ALL')
        V[f'pi05_mp_{q}'] = ((100 * float(r['share']), 100 * float(r['init_lo']), 100 * float(r['init_hi']), int(r['n_pairs'])),
                             f'rep_pi05/campaign_A4_matched_pairs.csv stac_single q={q} ALL share [init], n_pairs')
    a4 = rows(f('rep', 'A4_matched_pairs.csv'))
    rs = [x for x in a4 if x['detector'] == 'stac_single' and x['window'] == 'q=0.50' and x['fail_type'] == 'ALL']
    V['smolvla_mp_050'] = (100 * float(rs[0]['share']), 'rep/A4_matched_pairs.csv stac_single q=0.50 ALL share (first matching row)')
    p2 = pick(rows(f('rep_pi05', 'campaign_P2_correlation.csv')), task='pooled')
    V['pi05_spearman'] = ((float(p2['spearman']), float(p2['spearman_lo']), float(p2['spearman_hi'])), 'rep_pi05/campaign_P2_correlation.csv pooled spearman [lo, hi]')
    txt = open(f('gpu0_rerun', 'pb_lead_check_pi0.txt')).read()
    m = re.search(r'corrected correlation ([-\d.]+) \[([-\d.]+), ([-\d.]+)\]', txt)
    V['pi05_corrected'] = (tuple(float(x) for x in m.groups()), "gpu0_rerun/pb_lead_check_pi0.txt line 'centred Pearson …': corrected correlation [bootstrap]")
    txt = open(f('gpu0_rerun', 'pb_pi05_checks.txt')).read()
    m = re.search(r'without KITCHEN_SCENE8: (\d+) episodes, (\d+) failures.*?correlation ([\d.]+) \[([\d.]+), ([\d.]+)\]', txt)
    m2 = re.search(r'KITCHEN_SCENE8 alone: (\d+) episodes, (\d+) failures', txt)
    V['pi05_no_hard'] = ((float(m.group(3)), float(m.group(4)), float(m.group(5)), int(m2.group(2))), 'gpu0_rerun/pb_pi05_checks.txt (a): nine tasks without KITCHEN_SCENE8 correlation [ci]; KITCHEN_SCENE8 failures')

    # --- re-planning
    s1 = pick(rows(f('replan', 'S1_failure_rate.csv')), scope='pooled')
    V['replan_dfail'] = (100 * float(s1['diff_r5_minus_r10_matched']), 'replan/S1_failure_rate.csv pooled diff_r5_minus_r10_matched')
    s2r = pick(rows(f('replan', 'S2_icc.csv')), scope='pooled')
    V['replan_icc'] = ((float(s2r['icc_r5']), float(s2r['icc_r5_init_lo']), float(s2r['icc_r5_init_hi'])), 'replan/S2_icc.csv pooled icc_r5 [init]')

    # --- anomalies (own/event_conditioned_*)
    br = rows(f('own', 'event_conditioned_A_base_rates.csv'))
    V['anom_base'] = (tuple(float(r['% succ with']) for r in br if r['suite'] == 'ALL' and r['anomaly'] in ('failed grasp attempt', 'failed grasp attempt; post-grasp re-closures excluded')),
                      "own/event_conditioned_A_base_rates.csv suite ALL '% succ with': 'failed grasp attempt'; '… post-grasp re-closures excluded'")
    ba = rows(f('own', 'event_conditioned_B_auroc.csv'))
    def rng(pop):
        xs = [float(r['auroc_x100']) for r in ba if r['population'] == pop and r['pairing'] == 'task' and r['k'] in ('1', '2', '3')]
        return (min(xs), max(xs))
    V['anom_recovery'] = ((rng('first_failed_grasp'), rng('first_failed_grasp_excl_post_grasp')), 'own/event_conditioned_B_auroc.csv pairing task, k = 1-3, all scores: min-max (label; excl)')
    bref = rows(f('own', 'event_conditioned_B_reference.csv'))
    def rref(scores):
        xs = [float(r['auroc_x100']) for r in bref if r['reference'].startswith('R2') and r['k'] in ('1', '2', '3') and r['score'] in scores
              and r['population'] == 'first_failed_grasp']
        return (min(xs), max(xs), len(xs))
    V['anom_ref'] = ((rref(('tce', 'tce_rm', 'stac', 'full', 'feat_only')), rref(('safe_lstm',)), rref(('safe_mlp',))),
                     'own/event_conditioned_B_reference.csv R2, k = 1-3, population first_failed_grasp: action-based (tce, tce_rm, stac, full, feat_only) / safe_lstm / safe_mlp min-max')
    dt = rows(f('own', 'event_conditioned_D_timing.csv'))
    V['anom_timing'] = ([(r['variant'], r['excess_pp'], r['pct_event_to_timer'], r['pct_not_before_timer']) for r in dt], 'own/event_conditioned_D_timing.csv: variant, excess_pp, pct_event_to_timer, pct_not_before_timer')
    ds = rows(f('own', 'event_conditioned_D_successes.csv'))
    V['anom_succ'] = ([(r['variant'], r['subset'], r['% alarmed (band)']) for r in ds if r['outcome'] == 'success'], "own/event_conditioned_D_successes.csv outcome success: variant, subset, '% alarmed (band)'")
    return V


if __name__ == '__main__':
    base = sys.argv[1] if len(sys.argv) > 1 else R
    for k, (v, l) in values(base).items():
        print(f'{k}\t{v}\t{l}')
