"""Figure 1 rates are sourced from the paired CPU reference-grid evidence."""

import shutil
import struct
import subprocess
import sys
from statistics import median

import pytest

from manuscript_aamlad.figures import build_graphical_abstract as figure


def test_reference_grid_rates_match_saved_evidence():
    assert callable(getattr(figure, 'load_rates', None)), 'Figure 1 needs a public evidence loader'
    unadjusted, calibrated = figure.load_rates()
    assert (len(unadjusted), len(calibrated)) == (18, 18)
    assert [key for key, _ in unadjusted] == [key for key, _ in calibrated]
    assert (min(rate for _, rate in unadjusted), median(rate for _, rate in unadjusted),
            max(rate for _, rate in unadjusted)) == pytest.approx((0.0, 0.0625, 0.165))
    assert (min(rate for _, rate in calibrated), median(rate for _, rate in calibrated),
            max(rate for _, rate in calibrated)) == pytest.approx((0.665, 0.9625, 1.17))


def test_duplicate_selected_key_with_equivalent_numeric_filter_is_rejected(tmp_path):
    source = figure.EVIDENCE / 'R33/c_sensitivity_r2_cells.csv'
    calibrated = tmp_path / 'calibrated.csv'
    calibrated.write_text(source.read_text() + 'cpu,0.010,3.5810,5,100,0.01\n')
    with pytest.raises(ValueError, match='duplicate'):
        figure.load_rates(calibrated_path=calibrated)


@pytest.mark.parametrize('corruption', ['missing', 'duplicate', 'mismatched', 'nonfinite', 'out_of_range'])
def test_loader_rejects_unusable_evidence(tmp_path, corruption):
    source = figure.EVIDENCE / 'CALIB_PAPER_CPU/grid.csv'
    header, *rows = source.read_text().splitlines()
    if corruption == 'missing':
        rows.pop()
    elif corruption == 'duplicate':
        rows.append(rows[0])
    else:
        fields = rows[0].split(',')
        fields[0 if corruption == 'mismatched' else 3] = {
            'mismatched': '6', 'nonfinite': 'nan', 'out_of_range': '1.5'
        }[corruption]
        rows[0] = ','.join(fields)
    grid = tmp_path / 'grid.csv'
    grid.write_text('\n'.join([header, *rows]) + '\n')
    with pytest.raises(ValueError):
        figure.load_rates(grid_path=grid)


@pytest.mark.parametrize('corruption', ['missing', 'mismatched', 'nonfinite', 'out_of_range'])
def test_loader_rejects_unusable_selected_rates(tmp_path, corruption):
    source = figure.EVIDENCE / 'R33/c_sensitivity_r2_cells.csv'
    rows = source.read_text().splitlines()
    index = next(i for i, row in enumerate(rows) if row.startswith('cpu,0.01,3.581,'))
    fields = rows[index].split(',')
    column, replacement = {
        'missing': (2, '3.580'), 'mismatched': (3, '6'),
        'nonfinite': (5, 'inf'), 'out_of_range': (5, '-0.1')
    }[corruption]
    fields[column] = replacement
    rows[index] = ','.join(fields)
    calibrated = tmp_path / 'calibrated.csv'
    calibrated.write_text('\n'.join(rows) + '\n')
    with pytest.raises(ValueError):
        figure.load_rates(calibrated_path=calibrated)


def test_print_offsets_separate_nearby_rates_without_horizontal_jitter():
    assert callable(getattr(figure, 'vertical_offsets', None)), 'Nearby rates need non-overlapping vertical offsets'
    assert figure.vertical_offsets([0.0, 0.01, 0.02]) == pytest.approx([0.0, 0.12, -0.12])
    for row in figure.load_rates():
        values = [rate for _, rate in row]
        offsets = figure.vertical_offsets(values)
        assert max(abs(y) for y in offsets) <= 0.48
        for i in range(len(values)):
            for j in range(i):
                assert abs(values[i] - values[j]) >= 0.04 - 1e-9 or abs(offsets[i] - offsets[j]) >= 0.12 - 1e-9


def test_plot_rejects_rates_that_cannot_fit_the_fixed_print_layout():
    with pytest.raises(ValueError, match='too crowded'):
        figure.vertical_offsets([0.0] * 18)


def test_rendered_points_change_when_evidence_changes(tmp_path):
    original = tmp_path / 'original'
    changed = tmp_path / 'changed'
    grid = tmp_path / 'grid.csv'
    source = figure.EVIDENCE / 'CALIB_PAPER_CPU/grid.csv'
    grid.write_text(source.read_text().replace('5,100,0.05,4.999999999999449e-05,',
                                               '5,100,0.05,0.005,'))
    figure.build(output_dir=original)
    figure.build(output_dir=changed, grid_path=grid)
    assert (original / 'fig_graphical_abstract.png').read_bytes() != (
        changed / 'fig_graphical_abstract.png').read_bytes()


def test_cli_renders_data_driven_pdf_and_matching_png(tmp_path):
    result = subprocess.run([sys.executable, str(figure.HERE / 'build_graphical_abstract.py'),
                             '--output-dir', str(tmp_path)], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    pdf = tmp_path / 'fig_graphical_abstract.pdf'
    png = tmp_path / 'fig_graphical_abstract.png'
    assert pdf.is_file() and png.is_file()
    assert pdf.read_bytes().startswith(b'%PDF-')
    data = png.read_bytes()
    assert data.startswith(b'\x89PNG\r\n\x1a\n')
    assert struct.unpack('>II', data[16:24]) == pytest.approx(
        (122 / 25.4 * 150, 83 / 25.4 * 150), abs=2)
    if shutil.which('pdftotext'):
        text = subprocess.check_output(['pdftotext', str(pdf), '-'], text=True)
        for label in ('False-positive rate (%)', 'Target 1%',
                      'Unadjusted (Johnstone)', 'Calibrated (c = 3.581)', '20,000'):
            assert label in ' '.join(text.split())
