"""Render saved cloud frames only. Run from the project root with .venv Python."""
from pathlib import Path
import hashlib
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[1]
SAVED = ROOT / 'results/ibrahim_binary_qkd_20261112'
FIGURES = ROOT / 'figures'
STEM = 'figure_A_gaussian_and_binary_qkd'
SLOTS = [0, 500, 999]
CAPTION = ('Spatiotemporal evolution of the Gaussian cloud field and corresponding '
           'diagnostic binary classification based on an illustrative cloud '
           'attenuation threshold of 0.1 dB.')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    cfg = json.loads((SAVED / 'configuration.json').read_text())
    source_hashes = json.loads((SAVED / 'input_hashes.json').read_text())
    manifest = json.loads((SAVED / 'artifact_hashes.json').read_text())
    for name, digest in source_hashes.items():
        assert sha(ROOT / name) == digest, name
    binary_path = SAVED / 'diagnostic_binary_blockage.npz'
    assert sha(binary_path) == manifest[binary_path.name]
    source_hashes[binary_path.relative_to(ROOT).as_posix()] = sha(binary_path)
    with np.load(ROOT / cfg['gaussian_input'], allow_pickle=False) as data:
        g = data['X']
        coords = {key: data[key] for key in ['time_s', 'x_m', 'y_m']}
        original_settings = json.loads(str(data['metadata_json']))
    assert original_settings['parameters']['vx_m_s'] == -5
    assert original_settings['parameters']['vy_m_s'] == 0
    attenuation_path = ROOT / cfg['continuous_directory'] / 'cloud_attenuation_db.npz'
    with np.load(attenuation_path, allow_pickle=False) as data:
        a = data['attenuation_db']
        for key, value in coords.items():
            np.testing.assert_array_equal(data[key], value)
    with np.load(binary_path, allow_pickle=False) as data:
        b = data['binary_blockage']
        resolved = data['resolved_mask']
        for key, value in coords.items():
            np.testing.assert_array_equal(data[key], value)
        assert str(data['axis_order']) == 't,y,x'
        assert 'ILLUSTRATIVE' in str(data['scope'])
        assert np.all(data['classification_status'] == 3)
    assert g.shape == a.shape == b.shape == (1000, 50, 50)
    assert cfg['diagnostic_threshold_db'] == .1
    assert np.isfinite(g).all() and np.isfinite(a).all()
    assert np.isin(b, [0, 1, 255]).all()
    np.testing.assert_array_equal(resolved, b != 255)
    np.testing.assert_array_equal(b[resolved], (a[resolved] >= .1).astype(np.uint8))
    np.testing.assert_array_equal(coords['time_s'][SLOTS], SLOTS)

    def edges(values):
        step = np.diff(values)
        np.testing.assert_allclose(step, step[0], rtol=0, atol=1e-12)
        return np.r_[values[0] - step[0] / 2, values + step[0] / 2] / 1000

    x, y = edges(coords['x_m']), edges(coords['y_m'])
    np.testing.assert_array_equal(x[[0, -1]], [0, 2])
    np.testing.assert_array_equal(y[[0, -1]], [0, 2])
    font = 'Times New Roman'
    try:
        font_manager.findfont(font, fallback_to_default=False)
    except ValueError:
        font = 'DejaVu Serif'
    plt.rcParams.update({'font.family': font, 'font.size': 7, 'mathtext.fontset': 'stix',
                         'axes.labelsize': 7, 'axes.titlesize': 8, 'xtick.labelsize': 7,
                         'ytick.labelsize': 7, 'axes.linewidth': .55,
                         'pdf.fonttype': 42, 'ps.fonttype': 42, 'savefig.facecolor': 'white'})
    figure_width, figure_height = 7.2, 3.25
    fig = plt.figure(figsize=(figure_width, figure_height), facecolor='white')
    lefts = [.105, .38, .655]
    height = .31
    width = height * figure_height / figure_width
    norm = float(np.max(np.abs(g)))
    colors = ['#edf3f8', '#163c67', '#adb4bc']
    cmap = ListedColormap(colors)
    binary_norm = BoundaryNorm([-.5, .5, 1.5, 2.5], 3)
    axes = []
    for row, bottom in enumerate([.595, .15]):
        for column, slot in enumerate(SLOTS):
            ax = fig.add_axes([lefts[column], bottom, width, height])
            axes.append(ax)
            if row == 0:
                cloud = ax.pcolormesh(x, y, g[slot], cmap='RdBu_r', vmin=-norm,
                                     vmax=norm, shading='flat', rasterized=False)
                ax.set_title(f'$t={slot}$ s', pad=4)
            else:
                states = np.where(b[slot] == 255, 2, b[slot])
                ax.pcolormesh(x, y, states, cmap=cmap, norm=binary_norm,
                              shading='flat', rasterized=False)
            ax.set(xlim=(0, 2), ylim=(0, 2), aspect='equal',
                   xticks=[0, 1, 2], yticks=[0, 1, 2], xlabel='$x$ (km)' if row else '')
            ax.xaxis.labelpad = 1
            if column == 0:
                ax.set_ylabel('$y$ (km)', labelpad=2)
            ax.tick_params(direction='out', width=.5, length=2, pad=1.5)
            ax.text(.035, .96, f'({chr(97 + row * 3 + column)})',
                    transform=ax.transAxes, va='top', fontsize=7.5,
                    bbox={'facecolor': 'white', 'edgecolor': 'none', 'alpha': .9, 'pad': .8})
    fig.text(.105, .977, 'Gaussian Cloud Field', fontsize=8, va='center')
    # The wind arrow sits outside the data panels, so no cloud cells are covered.
    axes[0].annotate('', xy=(.725, .977), xytext=(.85, .977),
                     xycoords=fig.transFigure, textcoords=fig.transFigure,
                     arrowprops={'arrowstyle': '-|>', 'lw': .8, 'color': '#263846'})
    fig.text(.863, .977, '5 m/s', fontsize=7, va='center')
    fig.text(.105, .502, 'Diagnostic Binary Classification', fontsize=8, va='center')
    fig.text(.50, .502, r'$G\ \longrightarrow\ A_{\rm cloud}\ \longrightarrow\ b$'
             '  (illustrative 0.1 dB threshold)', fontsize=7, va='center', color='#3b4650')
    cax = fig.add_axes([.875, .615, .012, height - .04])
    cb = fig.colorbar(cloud, cax=cax, ticks=[-4, -2, 0, 2, 4])
    cb.set_label('$G(x,y,t)$', labelpad=4)
    cb.ax.tick_params(width=.5, length=2.5, pad=2)
    cb.solids.set_rasterized(False)
    handles = [Patch(facecolor=colors[0], edgecolor='#8a98a5', linewidth=.4,
                     label=r'$b=0:\ A_{\rm cloud}<0.1$ dB'),
               Patch(facecolor=colors[1], edgecolor='none',
                     label=r'$b=1:\ A_{\rm cloud}\geq0.1$ dB')]
    if np.any(b[SLOTS] == 255):
        handles.append(Patch(facecolor=colors[2], label='255: undefined'))
    fig.legend(handles=handles, loc='lower center', bbox_to_anchor=(.49, .003),
               ncol=len(handles), frameon=False, fontsize=7, handlelength=1.5,
               columnspacing=3)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for heading in fig.texts:
        box = heading.get_window_extent(renderer)
        assert fig.bbox.contains(box.x0, box.y0) and fig.bbox.contains(box.x1, box.y1)
        for ax in axes:
            assert not box.overlaps(ax.xaxis.label.get_window_extent(renderer))
    for ax in axes:
        assert ax.get_xlim() == (0, 2) and ax.get_ylim() == (0, 2)
        assert ax.get_aspect() == 1
    FIGURES.mkdir(exist_ok=True)
    pdf = FIGURES / (STEM + '.pdf')
    png = FIGURES / (STEM + '.png')
    fig.savefig(pdf, metadata={'Title': 'Spatiotemporal Gaussian cloud field and diagnostic classification',
                              'Subject': CAPTION, 'Creator': Path(__file__).name})
    fig.savefig(png, dpi=400)
    plt.close(fig)
    (FIGURES / (STEM + '.caption.txt')).write_bytes((CAPTION + '\n').encode())
    for name, digest in source_hashes.items():
        assert sha(ROOT / name) == digest, name
    receipt = dict(status='CURRENTLY_VERIFIED_PASS', scope='SAVED_DATA_PRESENTATION_ONLY',
                   timestamps_s=SLOTS, axis_order='t,y,x', input_hashes=source_hashes,
                   producer_sha256=sha(Path(__file__)), font=font, width_inches=figure_width,
                   height_inches=figure_height, PNG_dpi=400, gaussian_limits=[-norm, norm],
                   interpolation='NONE: original vector quadrilateral cells',
                   source_metadata=original_settings, caption=CAPTION,
                   threshold_db=.1, threshold_scope='ILLUSTRATIVE_ONLY_NOT_FINITE_SIZE_SKR',
                   official_055_threshold_used=False, physical_transmittance_modified=False,
                   undefined_cells_in_display=int(np.sum(b[SLOTS] == 255)),
                   layout_assertions='PASS: equal axes, figure text unclipped, no heading/x-label overlap',
                   output_hashes={p.name: sha(p) for p in [pdf, png]},
                   reproduction='.venv/Scripts/python.exe -X utf8 -B scripts/plot_ieee_spatiotemporal_cloud.py')
    (FIGURES / (STEM + '.provenance.json')).write_bytes((json.dumps(receipt, indent=2) + '\n').encode())
    print(json.dumps({k: receipt[k] for k in ['timestamps_s', 'font', 'gaussian_limits', 'undefined_cells_in_display']}, indent=2))


if __name__ == '__main__':
    main()
