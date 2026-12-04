"""Generate publication-grade light and dark summary charts for the AI operating-model design simulation."""
from pathlib import Path
import csv
from collections import defaultdict
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'figures'
OUT.mkdir(exist_ok=True)

SUBTITLE = '443 workflows · 11 industries · parametric sensitivity model (not live measurements)'
FOOTER = 'operating-model-atlas · design_sim.py (central assumptions; 1.0× = as-is)'

DESIGNS = [
    'role_for_role', 'case_owner_all', 'case_owner_legal', 'shared_record_all',
    'shared_record_legal', 'checker_all', 'checker_legal',
]
SHORT_LABELS = [
    'Role for role\n(same handoffs)',
    'Case owner\nall controls',
    'Case owner\nlegal controls only',
    'Shared record\nall controls',
    'Shared record\nlegal controls only',
    'Independent checker\nall controls',
    'Independent checker\nlegal controls only',
]
LEGEND_LABELS = {
    'role_for_role': 'Role for role',
    'case_owner_legal': 'Case owner (legal)',
    'shared_record_legal': 'Shared record (legal)',
    'checker_legal': 'Independent checker (legal)',
}
PARAMS = {
    'agent_time': 'Agent time on desk work',
    'agent_queue': 'Agent queue wait',
    'batch_kept': 'Batch waits kept',
    'agent_error': 'Agent error rate',
    'handoff_loss': 'Loss per agent handoff',
    'record_loss_kept': 'Handoff loss kept (shared)',
    'owner_drift': 'Case owner drift',
    'shared_blind_spot': 'Shared record blind spot',
    'catch_person': "Person's catch rate",
    'catch_agent': "Agent's catch rate",
    'catch_checker': "Checker's catch rate",
    'checker_time': 'Final checker time',
    'repair_share': 'Repair work per defect',
}
ORG_NAMES = {
    'pension-investment-manager': 'Pension investment manager',
    'public-asset-manager': 'Public-sector asset manager',
    'power-generation-co': 'Power generation',
    'equipment-finance-co': 'Equipment finance',
    'freight-carrier-co': 'Trucking (LTL & truckload)',
    'oilfield-services-co': 'Oilfield services',
    'electric-distribution-utility': 'Electricity utility',
    'mining-operator-co': 'Gold mining',
    'general-contractor-co': 'General contractor',
    'diagnostic-lab-services-co': 'Medical laboratory',
    'community-hospital-corp': 'Community hospital',
}

THEMES = {
    'light': {
        'suffix': '',
        'bg': '#FAF9F6', 'ink': '#111111', 'muted': '#57534E', 'faint': '#78716C',
        'edge': '#D6D3CB', 'grid': '#E6E4DD', 'shade': '#F1EFE9', 'zone_blue': '#EEF4FB',
        'blue': '#1D63B8', 'blue2': '#3B82C4', 'blue_soft': '#6095D4', 'blue_line': '#93B4DC',
        'teal': '#0D9488', 'vermilion': '#D9480F', 'amber': '#D97706', 'purple': '#7C3AED',
        'slate': '#94A3B8', 'floor_bar': '#E5DEC9', 'callout_bg': '#FAF9F6',
        'warn_bg': '#FFF7ED', 'warn_edge': '#FED7AA', 'dot_edge': '#FFFFFF', 'bar_txt': '#FFFFFF',
    },
    'dark': {
        'suffix': '-dark',
        'bg': '#131824', 'ink': '#F3F4F6', 'muted': '#94A3B8', 'faint': '#64748B',
        'edge': '#2A344B', 'grid': '#20293D', 'shade': '#1A2233', 'zone_blue': '#152238',
        'blue': '#4C93E8', 'blue2': '#3B82D6', 'blue_soft': '#60A5FA', 'blue_line': '#3B5C8A',
        'teal': '#2DD4BF', 'vermilion': '#FB7185', 'amber': '#F59E0B', 'purple': '#A78BFA',
        'slate': '#64748B', 'floor_bar': '#2D2A24', 'callout_bg': '#182032',
        'warn_bg': '#2B1B22', 'warn_edge': '#7F1D1D', 'dot_edge': '#131824', 'bar_txt': '#0B111E',
    },
}


def read_csv(name):
    with (ROOT / name).open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


results = read_csv('design_sim_results.csv')
sensitivity = read_csv('design_sim_sensitivity.csv')
central = {r['design']: r for r in sensitivity if r['parameter'] == 'central'}

workflows = defaultdict(dict)
for r in results:
    key = (r['id'], r['org'])
    if r['design'] in workflows[key]:
        raise ValueError(f'Duplicate workflow design: {key} {r["design"]}')
    workflows[key][r['design']] = r


def log_ticks(ax, values=(0.2, 0.5, 1, 2, 5)):
    lo, hi = ax.get_xlim()
    ticks = [v for v in values if lo <= v <= hi]
    ax.xaxis.set_major_locator(FixedLocator(ticks))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}×'))
    ax.xaxis.set_minor_formatter(NullFormatter())


def render_all(theme_name):
    T = THEMES[theme_name]
    sfx = T['suffix']
    plt.rcParams.update({
        'figure.facecolor': T['bg'], 'axes.facecolor': T['bg'],
        'text.color': T['ink'], 'axes.labelcolor': T['ink'],
        'xtick.color': T['muted'], 'ytick.color': T['muted'],
        'axes.edgecolor': T['edge'], 'grid.color': T['grid'],
        'axes.spines.top': False, 'axes.spines.right': False,
        'font.family': 'sans-serif',
        'font.sans-serif': ['Segoe UI', 'Inter', 'DejaVu Sans', 'Arial'],
        'font.size': 10, 'axes.titlesize': 11, 'figure.dpi': 200, 'savefig.dpi': 200,
    })

    def add_hf(fig, title, subtitle=SUBTITLE, top_y=0.965, sub_gap=0.068):
        fig.text(0.03, top_y, title, ha='left', va='top', fontsize=13.5, fontweight='bold', color=T['ink'], linespacing=1.22)
        sub_y = top_y - (sub_gap if '\n' in title else 0.042)
        fig.text(0.03, sub_y, subtitle, ha='left', va='top', fontsize=9.4, color=T['muted'])
        fig.text(0.03, 0.015, FOOTER, ha='left', va='bottom', fontsize=8.3, color=T['faint'])

    # 1. DESIGN MEDIANS
    fig, axes = plt.subplots(1, 3, figsize=(12.2, 6.2), sharey=True, gridspec_kw={'wspace': 0.14})
    y = np.array([0.0, 1.15, 2.05, 3.20, 4.10, 5.25, 6.15])
    dividers = [0.58, 2.62, 4.68]

    ax = axes[0]
    vals = [float(central[d]['elapsed']) for d in DESIGNS]
    ax.barh(y, vals, height=0.62, color=[T['blue'] if i == 0 else T['blue2'] for i in range(len(DESIGNS))], zorder=3)
    ax.set_xlim(0, 1.14)
    ax.set_xticks([0.0, 0.25, 0.5, 0.75, 1.0])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}×'))
    ax.axvline(1.0, color=T['muted'], linewidth=1.1, linestyle='--', zorder=2)
    ax.text(1.0, 1.015, 'as-is (1.0×)', transform=ax.get_xaxis_transform(), ha='center', va='bottom', fontsize=8.8, color=T['muted'])
    for pos, val in zip(y, vals):
        ax.text(val - 0.03, pos, f'{val:.2f}×', va='center', ha='right', fontsize=9.5, fontweight='bold', color=T['bar_txt'], zorder=4)
    ax.set_title('Elapsed time', fontsize=11.2, fontweight='bold', pad=22, color=T['ink'])
    ax.set_xlabel('Relative to as-is (lower is faster)', fontsize=9.2, color=T['muted'], labelpad=6)
    ax.grid(axis='x', linewidth=0.6, zorder=0)

    ax = axes[1]
    vals = [float(central[d]['person']) for d in DESIGNS]
    ax.barh(y, vals, height=0.62, color=T['blue'], zorder=3)
    ax.set_xlim(0, 1.14)
    ax.set_xticks([0.0, 0.25, 0.5, 0.75, 1.0])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}×'))
    ax.axvline(1.0, color=T['muted'], linewidth=1.1, linestyle='--', zorder=2)
    ax.text(1.0, 1.015, 'as-is (1.0×)', transform=ax.get_xaxis_transform(), ha='center', va='bottom', fontsize=8.8, color=T['muted'])
    for pos, val in zip(y, vals):
        ax.text(val + 0.03, pos, f'{val:.2f}×', va='center', ha='left', fontsize=9.5, fontweight='bold', color=T['ink'], zorder=4)
    ax.set_title("People's hands-on time", fontsize=11.2, fontweight='bold', pad=22, color=T['ink'])
    ax.set_xlabel('Relative to as-is (lower is less effort)', fontsize=9.2, color=T['muted'], labelpad=6)
    ax.grid(axis='x', linewidth=0.6, zorder=0)

    ax = axes[2]
    vals = [float(central[d]['escaped']) for d in DESIGNS]
    ax.set_xscale('log')
    ax.set_xlim(0.22, 5.8)
    log_ticks(ax, (0.25, 0.5, 1, 2, 5))
    ax.axvline(1.0, color=T['ink'], linewidth=1.1, linestyle='--', zorder=2)
    ax.text(1.0, 1.015, 'as-is (1.0×)', transform=ax.get_xaxis_transform(), ha='center', va='bottom', fontsize=8.8, color=T['muted'])
    for pos, val in zip(y, vals):
        if val >= 1.0:
            ax.barh(pos, val - 1.0, left=1.0, height=0.62, color=T['vermilion'], zorder=3)
            ax.text(val * 1.10, pos, f'{val:.2f}×', va='center', ha='left', fontsize=9.5, fontweight='bold', color=T['vermilion'], zorder=4)
        else:
            ax.barh(pos, 1.0 - val, left=val, height=0.62, color=T['teal'], zorder=3)
            ax.text(val * 0.90, pos, f'{val:.2f}×', va='center', ha='right', fontsize=9.5, fontweight='bold', color=T['teal'], zorder=4)
    ax.set_title('Escaped defects (log scale)', fontsize=11.2, fontweight='bold', pad=22, color=T['ink'])
    ax.set_xlabel('← fewer defects   |   more defects →', fontsize=9.2, color=T['muted'], labelpad=6)
    ax.grid(axis='x', linewidth=0.6, zorder=0)

    for a in axes:
        a.spines['left'].set_visible(False)
        a.tick_params(axis='y', length=0)
        for dline in dividers:
            a.axhline(dline, color=T['grid'], linewidth=0.9, zorder=1)
    axes[0].set_yticks(y, SHORT_LABELS, fontsize=9.3, color=T['ink'])
    axes[0].invert_yaxis()

    role, chk = central['role_for_role'], central['checker_all']
    add_hf(
        fig,
        f"Role for role cuts human effort to {float(role['person']):.2f}×, but cycle time only to {float(role['elapsed']):.2f}×\n"
        f"and only an independent checker cuts escaped defects (to {float(chk['escaped']):.2f}×)",
        top_y=0.97, sub_gap=0.078,
    )
    fig.subplots_adjust(left=0.19, right=0.975, top=0.76, bottom=0.13)
    fig.savefig(OUT / f'design_medians{sfx}.png', dpi=200)
    plt.close(fig)

    # 2. ROLE-FOR-ROLE VS REDESIGN
    pts = []
    for (wid, org), rows in workflows.items():
        xv = float(rows['role_for_role']['elapsed_vs_as_is'])
        yv = min(float(rows[d]['elapsed_vs_as_is']) for d in ['case_owner_all', 'shared_record_all', 'checker_all'])
        pts.append((xv, yv, wid))
    n_faster = sum(yv < xv - 0.02 for xv, yv, _ in pts)
    in_range = [p for p in pts if p[0] <= 1.12]
    outliers = [p for p in pts if p[0] > 1.12]

    fig, ax = plt.subplots(figsize=(11.2, 6.2))
    LIM = 1.12
    ax.fill_between([0, LIM], [0, 0], [0, LIM], color=T['zone_blue'], alpha=0.7, zorder=0)
    ax.plot([0, LIM], [0, LIM], color=T['muted'], linewidth=1.2, linestyle='--', zorder=2)

    faster = [p for p in in_range if p[1] < p[0] - 0.02]
    similar = [p for p in in_range if p[1] >= p[0] - 0.02]
    ax.scatter([p[0] for p in similar], [p[1] for p in similar], s=30, color=T['slate'], alpha=0.62,
               edgecolors=T['dot_edge'], linewidths=0.5, zorder=3, label=f'Within 2% of role-for-role ({len(similar)})')
    ax.scatter([p[0] for p in faster], [p[1] for p in faster], s=38, color=T['blue'], alpha=0.86,
               edgecolors=T['dot_edge'], linewidths=0.55, zorder=4, label=f'Redesign faster by >2% ({len(faster) + len(outliers)})')

    ax.text(0.14, 0.96, 'Diagonal: same speed', fontsize=9.2, color=T['muted'], ha='left', va='top')
    ax.text(0.32, 0.05, 'Below line: redesign is faster\nwhile keeping every control', fontsize=9.4, fontweight='bold',
            color=T['blue'], ha='left', va='bottom')

    by_id = {p[2]: p for p in pts}
    for wid, text, xytext in [
        ('ofs-hs-pre-job-hazard-assessment', 'Pre-job hazard assessment\n(1.00× → 0.27×)', (0.62, 0.10)),
        ('dls-cl-result-reporting', 'Lab result reporting\n(0.98× → 0.33×)', (0.64, 0.23)),
        ('hosp-dh-chart-coding', 'Hospital chart coding\n(0.94× → 0.37×)', (0.40, 0.34)),
    ]:
        if wid in by_id:
            px, py, _ = by_id[wid]
            ax.scatter([px], [py], s=58, color=T['vermilion'], edgecolors=T['dot_edge'], linewidths=0.9, zorder=6)
            ax.annotate(
                text, xy=(px, py), xytext=xytext, fontsize=8.8, color=T['ink'], ha='left', va='center',
                bbox=dict(boxstyle='round,pad=0.3', facecolor=T['callout_bg'], edgecolor=T['edge'], linewidth=0.8),
                arrowprops=dict(arrowstyle='->', color=T['muted'], lw=0.9, connectionstyle='arc3,rad=0.12'), zorder=7,
            )

    for ox, oy, _ in outliers:
        ax.scatter([LIM - 0.012], [oy], s=68, marker='>', color=T['vermilion'], edgecolors=T['dot_edge'], linewidths=0.8, zorder=7)
        ax.annotate(
            f'1 off-scale outlier →\nProvide intensive care\n({ox:.2f}× vs {oy:.2f}×)',
            xy=(LIM - 0.016, oy), xytext=(0.68, 1.01), fontsize=8.8, color=T['ink'], ha='left', va='center',
            bbox=dict(boxstyle='round,pad=0.35', facecolor=T['warn_bg'], edgecolor=T['vermilion'], linewidth=0.9),
            arrowprops=dict(arrowstyle='->', color=T['vermilion'], lw=1.1, connectionstyle='arc3,rad=-0.08'), zorder=8,
        )

    ax.set_xlim(0.0, LIM); ax.set_ylim(0.0, LIM)
    ax.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0]); ax.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}×'))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}×'))
    ax.set_xlabel('Role-for-role elapsed time (1.0× = as-is)', fontsize=10, labelpad=7)
    ax.set_ylabel('Fastest redesign (all controls kept)', fontsize=10, labelpad=7)
    ax.grid(True, linewidth=0.6, zorder=0)
    ax.legend(loc='upper left', frameon=True, facecolor=T['callout_bg'], edgecolor=T['grid'], fontsize=9.2, bbox_to_anchor=(0.01, 0.99))
    add_hf(fig, f'Workflow redesign beats role-for-role in {n_faster} of {len(pts)} processes\nwhile keeping every existing control', top_y=0.968, sub_gap=0.075)
    fig.subplots_adjust(left=0.09, right=0.97, top=0.80, bottom=0.14)
    fig.savefig(OUT / f'design_role_for_role_vs_redesign{sfx}.png', dpi=200)
    plt.close(fig)

    # 3. FIXED WAIT CEILING
    fw_pts = [(float(rows['shared_record_legal']['as_is_fixed_wait_share']),
               float(rows['shared_record_legal']['elapsed_vs_as_is']), wid)
              for (wid, _), rows in workflows.items()]
    median_wait = float(np.median([p[0] for p in fw_pts]))

    fig, ax = plt.subplots(figsize=(11.2, 6.2))
    ax.fill_between([0, 1.02], [0, 0], [0, 1.02], color=T['shade'], alpha=0.85, zorder=0)
    ax.plot([0, 1.02], [0, 1.02], color=T['muted'], linewidth=1.2, linestyle='--', zorder=2)
    ax.axvline(median_wait, color=T['vermilion'], linewidth=1.3, linestyle=':', zorder=2)
    ax.text(
        median_wait + 0.015, 1.06,
        f'Median: {median_wait * 100:.0f}% fixed wait\n(half lie to the right →)',
        fontsize=9.0, fontweight='bold', color=T['vermilion'], ha='left', va='top',
        bbox=dict(boxstyle='round,pad=0.3', facecolor=T['callout_bg'], edgecolor=T['warn_edge'], linewidth=0.9), zorder=7,
    )
    right_half = [p for p in fw_pts if p[0] >= median_wait]
    left_half = [p for p in fw_pts if p[0] < median_wait]
    ax.scatter([p[0] for p in left_half], [p[1] for p in left_half], s=32, color=T['blue_soft'], alpha=0.68,
               edgecolors=T['dot_edge'], linewidths=0.5, zorder=3)
    ax.scatter([p[0] for p in right_half], [p[1] for p in right_half], s=36, color=T['blue'], alpha=0.88,
               edgecolors=T['dot_edge'], linewidths=0.55, zorder=4)
    ax.text(0.68, 0.34, 'Impossible zone:\nwaits no AI design removes\n(outside parties, transit, notice periods)',
            fontsize=9.2, color=T['muted'], ha='center', va='center', style='italic')

    fw_by_id = {p[2]: p for p in fw_pts}
    for wid, text, xytext in [
        ('dls-cs-client-inquiries', 'Answer patient inquiries\n(0% fixed wait → 0.11×)', (0.10, 0.06)),
        ('bank-business-kyc-onboarding', 'Business KYC onboarding\n(66% fixed wait → 0.86×)', (0.41, 0.86)),
        ('dls-cd-appointment-booking', 'Book lab appointments\n(95% fixed wait → 1.00×)', (0.70, 1.03)),
    ]:
        if wid in fw_by_id:
            px, py, _ = fw_by_id[wid]
            ax.scatter([px], [py], s=58, color=T['vermilion'], edgecolors=T['dot_edge'], linewidths=0.9, zorder=6)
            ax.annotate(
                text, xy=(px, py), xytext=xytext, fontsize=8.7, color=T['ink'], ha='left', va='center',
                bbox=dict(boxstyle='round,pad=0.28', facecolor=T['callout_bg'], edgecolor=T['edge'], linewidth=0.8),
                arrowprops=dict(arrowstyle='->', color=T['muted'], lw=0.9, connectionstyle='arc3,rad=0.10'), zorder=7,
            )

    ax.set_xlim(-0.035, 1.03); ax.set_ylim(0.0, 1.08)
    ax.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{int(round(v * 100))}%'))
    ax.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}×'))
    ax.set_xlabel('Share of baseline elapsed time in fixed waits', fontsize=10, labelpad=7)
    ax.set_ylabel('Shared-record elapsed time (1.0× = as-is)', fontsize=10, labelpad=7)
    ax.grid(True, linewidth=0.6, zorder=0)
    add_hf(fig, f'Half of processes spend at least {median_wait * 100:.0f}% of elapsed time\nin fixed waits no AI design removes', top_y=0.968, sub_gap=0.075)
    fig.subplots_adjust(left=0.09, right=0.97, top=0.80, bottom=0.14)
    fig.savefig(OUT / f'design_fixed_wait_ceiling{sfx}.png', dpi=200)
    plt.close(fig)

    # 4. PARAMETER SENSITIVITY
    selected = ['role_for_role', 'case_owner_legal', 'shared_record_legal', 'checker_legal']
    sel_colors = [T['blue'], T['amber'], T['purple'], T['teal']]
    param_stats, max_elapsed_span, widest_escaped = {}, 0.0, (0.0, '')
    for parameter in PARAMS:
        e_max, d_max, data_map = 0.0, 0.0, {}
        for design in selected:
            rows = sorted((r for r in sensitivity if r['parameter'] == parameter and r['design'] == design),
                          key=lambda r: float(r['value']))
            el_lo, el_hi = float(rows[0]['elapsed']), float(rows[1]['elapsed'])
            es_lo, es_hi = float(rows[0]['escaped']), float(rows[1]['escaped'])
            el_span, es_span = abs(el_hi - el_lo), abs(np.log(es_hi / es_lo))
            e_max, d_max = max(e_max, el_span), max(d_max, es_span)
            max_elapsed_span = max(max_elapsed_span, el_span)
            if es_span > widest_escaped[0]:
                widest_escaped = (es_span, parameter)
            data_map[design] = {
                'elapsed': (min(el_lo, el_hi), max(el_lo, el_hi), float(central[design]['elapsed']), el_span),
                'escaped': (min(es_lo, es_hi), max(es_lo, es_hi), float(central[design]['escaped']), es_span),
            }
        param_stats[parameter] = {'score': (d_max / 2.2) + (e_max / 0.12), 'designs': data_map}
    ordered_params = sorted(PARAMS.keys(), key=lambda p: -param_stats[p]['score'])

    fig, axes = plt.subplots(1, 2, figsize=(12.2, 8.0), sharey=True, gridspec_kw={'wspace': 0.09})
    for ax, metric, title, xlabel in zip(
        axes, ['elapsed', 'escaped'], ['Elapsed time', 'Escaped defects (log scale)'],
        ['Relative to as-is (1.0× = no change)', '← fewer defects   |   more defects →'],
    ):
        for i, parameter in enumerate(ordered_params):
            if i % 2 == 1:
                ax.axhspan(i - 0.48, i + 0.48, color=T['shade'], alpha=0.6, zorder=0)
            for j, (design, color) in enumerate(zip(selected, sel_colors)):
                lo, hi, mid, span = param_stats[parameter]['designs'][design][metric]
                pos = i + (j - 1.5) * 0.165
                active = (span >= 0.004) if metric == 'elapsed' else (span >= 0.03)
                if active:
                    ax.plot([lo, hi], [pos, pos], color=color, linewidth=3.0, solid_capstyle='round', zorder=3)
                    ax.scatter([mid], [pos], s=36, color=color, edgecolor=T['dot_edge'], linewidth=0.8, zorder=4)
                else:
                    ax.scatter([mid], [pos], s=14, color=color, alpha=0.22, linewidths=0, zorder=2)
        if metric == 'escaped':
            ax.set_xscale('log'); ax.set_xlim(0.12, 6.2); log_ticks(ax, (0.2, 0.5, 1, 2, 5))
        else:
            ax.set_xlim(0.61, 1.03)
            ax.set_xticks([0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 1.00])
            ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:.2f}×'))
        ax.axvline(1.0, color=T['muted'], linewidth=1.0, linestyle='--', zorder=1)
        ax.text(1.0, 1.012, 'as-is', transform=ax.get_xaxis_transform(), ha='center', va='bottom', fontsize=8.5, color=T['muted'])
        ax.grid(axis='x', linewidth=0.6, zorder=0)
        ax.spines['left'].set_visible(False); ax.tick_params(axis='y', length=0)
        ax.set_title(title, fontsize=11.2, fontweight='bold', pad=20, color=T['ink'])
        ax.set_xlabel(xlabel, fontsize=9.2, color=T['muted'], labelpad=6)

    axes[0].set_yticks(np.arange(len(ordered_params)), [PARAMS[p] for p in ordered_params], fontsize=9.4, color=T['ink'])
    axes[0].invert_yaxis()
    handles = [Line2D([0], [0], color=c, marker='o', markeredgecolor=T['dot_edge'], markersize=6.5, linewidth=2.8, label=LEGEND_LABELS[d])
               for d, c in zip(selected, sel_colors)]
    fig.legend(handles=handles, loc='upper left', ncol=4, frameon=False, fontsize=9.1,
               bbox_to_anchor=(0.025, 0.888), columnspacing=1.5, handletextpad=0.5)
    add_hf(
        fig,
        f"Elapsed time moves at most {max_elapsed_span:.2f}× ({int(round(max_elapsed_span * 100))} pp);\n"
        f"escaped defects swing most with {PARAMS[widest_escaped[1]]}",
        subtitle='Sorted by impact. Bold bars = active sensitivity ranges; faint dots = unchanged.',
        top_y=0.975, sub_gap=0.060,
    )
    fig.subplots_adjust(left=0.24, right=0.975, top=0.77, bottom=0.10)
    fig.savefig(OUT / f'design_sensitivity{sfx}.png', dpi=200)
    plt.close(fig)

    # 5. BY INDUSTRY
    by_org = defaultdict(lambda: defaultdict(list))
    for (wid, org), dmap in workflows.items():
        if org in ORG_NAMES:
            for d in ('role_for_role', 'checker_legal'):
                by_org[org][d].append(dmap[d])
    ind_rows = []
    for org, dmap in by_org.items():
        ind_rows.append((
            float(np.median([float(x['elapsed_vs_as_is']) for x in dmap['checker_legal']])),
            float(np.median([float(x['elapsed_vs_as_is']) for x in dmap['role_for_role']])),
            float(np.median([float(x['as_is_fixed_wait_share']) for x in dmap['role_for_role']])),
            float(np.median([float(x['escaped_vs_as_is']) for x in dmap['role_for_role']])),
            float(np.median([float(x['escaped_vs_as_is']) for x in dmap['checker_legal']])),
            len(dmap['role_for_role']), ORG_NAMES[org],
        ))
    ind_rows.sort(key=lambda t: t[0])

    fig, axes = plt.subplots(1, 2, figsize=(12.2, 6.6), sharey=True, gridspec_kw={'wspace': 0.10})
    yi = np.arange(len(ind_rows))

    ax = axes[0]
    for i, (chk_el, r4r_el, fw, r4r_def, chk_def, n_wf, name) in enumerate(ind_rows):
        if i % 2 == 1:
            ax.axhspan(i - 0.45, i + 0.45, color=T['shade'], alpha=0.6, zorder=0)
        ax.barh(i, fw, height=0.44, color=T['floor_bar'], zorder=1)
        ax.plot([chk_el, r4r_el], [i, i], color=T['blue_line'], linewidth=3.0, zorder=2)
        ax.scatter([r4r_el], [i], s=52, color=T['slate'], edgecolor=T['dot_edge'], linewidth=0.8, zorder=3)
        ax.scatter([chk_el], [i], s=64, color=T['blue'], edgecolor=T['dot_edge'], linewidth=0.9, zorder=4)
        ax.text(chk_el - 0.025, i, f'{chk_el:.2f}×', va='center', ha='right', fontsize=8.8, fontweight='bold', color=T['blue'], zorder=5)
    ax.axvline(1.0, color=T['muted'], linewidth=1.0, linestyle='--', zorder=2)
    ax.text(1.0, 1.015, 'as-is', transform=ax.get_xaxis_transform(), ha='center', va='bottom', fontsize=8.5, color=T['muted'])
    ax.set_xlim(0.0, 1.08); ax.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}×'))
    ax.grid(axis='x', linewidth=0.6, zorder=0); ax.spines['left'].set_visible(False); ax.tick_params(axis='y', length=0)
    ax.set_title('Median elapsed time vs. fixed-wait floor', fontsize=11.0, fontweight='bold', pad=20, color=T['ink'])
    ax.set_xlabel('Relative to as-is (lower is faster)', fontsize=9.2, color=T['muted'], labelpad=6)

    ax = axes[1]
    ax.set_xscale('log'); ax.set_xlim(0.22, 3.2); log_ticks(ax, (0.25, 0.5, 1, 2, 3))
    for i, (chk_el, r4r_el, fw, r4r_def, chk_def, n_wf, name) in enumerate(ind_rows):
        if i % 2 == 1:
            ax.axhspan(i - 0.45, i + 0.45, color=T['shade'], alpha=0.6, zorder=0)
        ax.plot([chk_def, r4r_def], [i, i], color=T['edge'], linewidth=2.4, zorder=2)
        ax.scatter([chk_def], [i], s=64, color=T['teal'], edgecolor=T['dot_edge'], linewidth=0.9, zorder=4)
        ax.scatter([r4r_def], [i], s=58, color=T['vermilion'], edgecolor=T['dot_edge'], linewidth=0.9, zorder=4)
        ax.text(chk_def * 0.90, i, f'{chk_def:.2f}×', va='center', ha='right', fontsize=8.8, fontweight='bold', color=T['teal'], zorder=5)
        ax.text(r4r_def * 1.09, i, f'{r4r_def:.2f}×', va='center', ha='left', fontsize=8.8, fontweight='bold', color=T['vermilion'], zorder=5)
    ax.axvline(1.0, color=T['ink'], linewidth=1.0, linestyle='--', zorder=2)
    ax.text(1.0, 1.015, 'as-is (1.0×)', transform=ax.get_xaxis_transform(), ha='center', va='bottom', fontsize=8.5, color=T['muted'])
    ax.grid(axis='x', linewidth=0.6, zorder=0); ax.spines['left'].set_visible(False); ax.tick_params(axis='y', length=0)
    ax.set_title('Escaped defects (log scale)', fontsize=11.0, fontweight='bold', pad=20, color=T['ink'])
    ax.set_xlabel('← fewer defects   |   more defects →', fontsize=9.2, color=T['muted'], labelpad=6)

    axes[0].set_yticks(yi, [f'{r[6]}  (n={r[5]})' for r in ind_rows], fontsize=9.3, color=T['ink'])
    axes[0].invert_yaxis()
    ind_handles = [
        Patch(facecolor=T['floor_bar'], edgecolor='none', label='Fixed-wait floor'),
        Line2D([0], [0], color=T['blue'], marker='o', markeredgecolor=T['dot_edge'], markersize=7, linewidth=0, label='Redesigned (elapsed)'),
        Line2D([0], [0], color=T['slate'], marker='o', markeredgecolor=T['dot_edge'], markersize=6.5, linewidth=0, label='Role for role (elapsed)'),
        Line2D([0], [0], color=T['teal'], marker='o', markeredgecolor=T['dot_edge'], markersize=7, linewidth=0, label='Checker (defects)'),
        Line2D([0], [0], color=T['vermilion'], marker='o', markeredgecolor=T['dot_edge'], markersize=7, linewidth=0, label='Role for role (defects)'),
    ]
    fig.legend(handles=ind_handles, loc='upper left', ncol=5, frameon=False, fontsize=8.6,
               bbox_to_anchor=(0.025, 0.878), columnspacing=1.2, handletextpad=0.4)
    add_hf(
        fig,
        'Asset managers cut cycle time nearly in half;\nhospitals and labs stay bounded by physical care — yet cut defects most',
        subtitle='Median workflow outcomes across 11 industries (419 organisation workflows, central assumptions).',
        top_y=0.972, sub_gap=0.068,
    )
    fig.subplots_adjust(left=0.25, right=0.975, top=0.76, bottom=0.12)
    fig.savefig(OUT / f'design_by_industry{sfx}.png', dpi=200)
    plt.close(fig)


render_all('light')
render_all('dark')
print('Generated light and dark charts (10 PNGs)')
