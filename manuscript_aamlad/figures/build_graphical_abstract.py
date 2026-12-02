"""Figure 1: the rank-PCA decision and measured CPU-grid false alarms."""

import argparse
import csv
import math
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parent / 'evidence'


def load_rates(grid_path=EVIDENCE / 'CALIB_PAPER_CPU/grid.csv',
               calibrated_path=EVIDENCE / 'R33/c_sensitivity_r2_cells.csv'):
    """Return paired (K, w), FPR-percent rows for the 18 CPU reference cells."""
    def read_cells(path, field, selected=False):
        cells = {}
        with open(path, newline='', encoding='utf-8') as stream:
            reader = csv.DictReader(stream)
            required = {'K', 'w', field}
            if selected:
                required |= {'implementation', 'alpha', 'c'}
            if not required <= set(reader.fieldnames or ()):
                raise ValueError(f'{path}: missing columns {required - set(reader.fieldnames or ())}')
            for row in reader:
                try:
                    if selected and not (row['implementation'] == 'cpu'
                                         and float(row['alpha']) == 0.01
                                         and float(row['c']) == 3.581):
                        continue
                    key = (int(row['K']), int(row['w']))
                    value = float(row[field])
                except (TypeError, ValueError) as error:
                    raise ValueError(f'{path}: malformed selected row {row}') from error
                if key in cells or not math.isfinite(value) or not 0 <= value <= 1:
                    raise ValueError(f'{path}: duplicate key or invalid FPR at {key}')
                cells[key] = value * 100
        if len(cells) != 18:
            raise ValueError(f'{path}: expected 18 unique (K, w) cells, got {len(cells)}')
        return cells

    unadjusted = read_cells(grid_path, 'FPR_johnstone')
    calibrated = read_cells(calibrated_path, 'FPR', selected=True)
    if unadjusted.keys() != calibrated.keys():
        raise ValueError('unadjusted and calibrated (K, w) keys differ')
    keys = sorted(unadjusted)
    return ([(key, unadjusted[key]) for key in keys],
            [(key, calibrated[key]) for key in keys])


def vertical_offsets(rates):
    """Dodge nearby rates vertically, keeping their numeric x coordinates intact."""
    # shortcut: spacing fits this 122 mm layout; recompute if axes or marker sizes change.
    offsets = []
    levels = [0, 1, -1, 2, -2, 3, -3, 4, -4]
    for index, rate in enumerate(rates):
        for level in levels:
            y = level * .12
            if all(abs(rate - rates[j]) >= .04 - 1e-9 or abs(y - offsets[j]) >= .12 - 1e-9
                   for j in range(index)):
                offsets.append(y)
                break
        else:
            raise ValueError('rates too crowded for the fixed Figure 1 layout')
    return offsets


def build(output_dir=HERE, grid_path=EVIDENCE / 'CALIB_PAPER_CPU/grid.csv',
          calibrated_path=EVIDENCE / 'R33/c_sensitivity_r2_cells.csv'):
    unadjusted, calibrated = load_rates(grid_path, calibrated_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    with plt.rc_context({'font.family': 'DejaVu Sans', 'pdf.fonttype': 42,
                         'font.size': 8, 'savefig.facecolor': 'white'}):
        fig = plt.figure(figsize=(122 / 25.4, 83 / 25.4), facecolor='white')
        ink = '#222222'
        fig.text(.045, .955, 'A  Screening the leading component', weight='bold',
                 size=9, color=ink, va='top')
        ax_flow = fig.add_axes([.045, .735, .91, .17])
        ax_flow.set_xlim(0, 1)
        ax_flow.set_ylim(0, 1)
        ax_flow.axis('off')
        for x, width, label in ((.02, .21, 'Data window'),
                                (.355, .29, 'Rank correlation\nmatrix'),
                                (.765, .215, 'Largest\neigenvalue')):
            ax_flow.add_patch(FancyBboxPatch((x, .22), width, .58,
                               boxstyle='round,pad=0.015,rounding_size=0.045',
                               edgecolor=ink, facecolor='#f1f1f1', linewidth=.8))
            ax_flow.text(x + width / 2, .51, label, ha='center', va='center',
                         fontsize=7.5, color=ink)
        for x0, x1 in ((.25, .34), (.66, .75)):
            ax_flow.add_patch(FancyArrowPatch((x0, .51), (x1, .51),
                              arrowstyle='-|>', mutation_scale=9, color=ink,
                              linewidth=1))
        fig.text(.045, .72, 'Under the null, variables are independent; both rules use the same eigenvalue.',
                 color=ink, fontsize=7.3)
        fig.text(.045, .68, 'Flag a component when its largest eigenvalue exceeds the threshold.',
                 color=ink, fontsize=7.3)

        fig.text(.045, .635, 'B  False alarms under independence', weight='bold',
                 size=9, color=ink)
        fig.text(.045, .595, 'CPU reference grid · 18 (K, w) pairs · 20,000 windows per pair',
                 fontsize=7.1, color=ink)
        axis = fig.add_axes([.355, .16, .60, .39])
        axis.set_xlim(0, 1.3)
        axis.set_ylim(-.5, 1.5)
        axis.set_yticks([])
        axis.set_xticks([0, .25, .5, .75, 1., 1.25])
        axis.set_xticklabels(['0', '.25', '.5', '.75', '1', '1.25'], fontsize=7)
        axis.set_xlabel('False-positive rate (%)', fontsize=8, labelpad=4)
        axis.spines[['top', 'right', 'left']].set_visible(False)
        axis.tick_params(axis='x', length=3, width=.7)
        axis.axvline(1, color=ink, linestyle=(0, (3, 2)), linewidth=1)
        axis.text(1.01, 1.43, 'Target 1%', fontsize=7.2, va='top', color=ink)
        unadjusted_rates = [rate for _, rate in unadjusted]
        calibrated_rates = [rate for _, rate in calibrated]
        axis.scatter(unadjusted_rates,
                     [1 + delta for delta in vertical_offsets(unadjusted_rates)], s=19, marker='s',
                     facecolors='white', edgecolors=ink, linewidths=.85, zorder=3,
                     clip_on=False)
        axis.scatter(calibrated_rates,
                     vertical_offsets(calibrated_rates), s=19, marker='o',
                     facecolors=ink, edgecolors=ink, linewidths=.5, zorder=3)
        fig.text(.045, .465, '□  Unadjusted (Johnstone)', fontsize=6.8,
                 va='center', color=ink)
        fig.text(.045, .27, '●  Calibrated (c = 3.581)', fontsize=6.8,
                 va='center', color=ink)
        for extension in ('pdf', 'png'):
            path = output_dir / f'fig_graphical_abstract.{extension}'
            fig.savefig(path, dpi=150 if extension == 'png' else None)
        plt.close(fig)
    return output_dir / 'fig_graphical_abstract.pdf', output_dir / 'fig_graphical_abstract.png'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=HERE)
    parser.add_argument('--grid', type=Path, default=EVIDENCE / 'CALIB_PAPER_CPU/grid.csv')
    parser.add_argument('--calibrated', type=Path, default=EVIDENCE / 'R33/c_sensitivity_r2_cells.csv')
    args = parser.parse_args()
    for path in build(args.output_dir, args.grid, args.calibrated):
        print(path)


if __name__ == '__main__':
    main()
