"""Independent 16x2 km frozen-flow reference illustration; no AR or QKD runs."""
from pathlib import Path
import argparse
import hashlib
import json
import sys
from dataclasses import asdict

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Rectangle, Patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.ibrahim_stationary_cloud import StationaryCloudConfig, SpectralDomain
from src.ibrahim_continuous_attenuation import (
    gaussian_to_clwc, specific_attenuation_db_km, path_attenuation_db,
    transmittance_from_db,
)

TIMES = np.array([0., 300., 1000.])
THRESHOLD_DB = .1
STEM = 'figure_A_gaussian_and_binary_qkd'
CAPTION = ('Extended 16 km by 2 km Gaussian-derived cloud reference map and diagnostic '
           'binary classification at an illustrative attenuation threshold of 0.1 dB. '
           'Red boxes mark 2 km by 2 km sampling windows at offsets 0, 1500 and 5000 m, '
           'corresponding to 0, 300 and 1000 s under frozen flow with wind -5 m/s. '
           'This is a separate frozen-flow illustration, not the original AR(1) sequence '
           'or a validated QKD-outage result.')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.write_bytes((json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n').encode())


def settings():
    base = json.loads((ROOT / 'configs/ibrahim_stationary_cloud.json').read_text())['simulation']
    base.update(nx=400, ny=50, slots=1001)
    with np.load(ROOT / 'results/ibrahim_stationary_cloud_20261111/cloud_fields.npz') as data:
        gamma = json.loads(str(data['metadata_json']))['gamma_fixed']
    cfg = json.loads((ROOT / 'configs/ibrahim_continuous_attenuation.json').read_text())
    primary = next(s for s in cfg['scenarios'] if s['name'] == cfg['primary_scenario'])
    return StationaryCloudConfig(**base), gamma, primary, cfg['wavelength_nm']


def build_arrays():
    config, gamma, scenario, wavelength = settings()
    domain = SpectralDomain(config)
    coefficients = domain.draw(np.random.Generator(np.random.PCG64(config.seed)))
    g = domain.crop(domain.to_real(coefficients))
    origins = -config.vx_m_s * TIMES
    assert np.array_equal(origins, [0, 1500, 5000])
    assert origins[-1] + 2000 <= 16000 and config.vy_m_s == 0
    # G_t(x,y)=G_ref(x-v_x*t,y): a translated reference, with NO AR innovations.
    # The half-cell shift at 1500 m evaluates the model's bandlimited Gaussian law;
    # nonlinear CLWC/attenuation/binary states are recomputed after that evaluation.
    windows = []
    for origin in origins:
        cells = float(origin / config.dx_m)
        if cells.is_integer():
            # Exact in-domain extraction avoids phase-rounding errors at integer cells.
            start = int(cells)
            windows.append(g[:, start:start+50].copy())
        else:
            windows.append(domain.crop(domain.to_real(
                coefficients * domain.shift_phase(-cells)))[:, :50])
    windows = np.stack(windows)

    def physical_fields(latent):
        liquid = gaussian_to_clwc(latent, scenario['l0_g_m3'], gamma)
        specific = specific_attenuation_db_km(liquid, scenario['droplet_cm3'], wavelength)
        a = path_attenuation_db(specific, scenario['thickness_km'], 0)
        t = transmittance_from_db(a)
        b = (a >= THRESHOLD_DB).astype(np.uint8)
        return liquid, a, t, b

    liquid, a, t, b = physical_fields(g)
    wl, wa, wt, wb = physical_fields(windows)
    arrays = dict(gaussian=g, clwc_g_m3=liquid, attenuation_db=a,
                  physical_transmittance=t, binary_classification=b,
                  x_m=(np.arange(400) + .5) * 40, y_m=(np.arange(50) + .5) * 40,
                  window_gaussian=windows, window_clwc_g_m3=wl,
                  window_attenuation_db=wa, window_physical_transmittance=wt,
                  window_binary_classification=wb, window_origin_x_m=origins,
                  window_time_s=TIMES, local_window_x_m=(np.arange(50) + .5) * 40,
                  local_window_y_m=(np.arange(50) + .5) * 40)
    info = dict(scope='NEW_INDEPENDENT_FROZEN_FLOW_REFERENCE_NOT_ORIGINAL_AR1',
                config=asdict(config), gamma_fixed_reused=gamma,
                attenuation_scenario=scenario, wavelength_nm=wavelength,
                threshold_db=THRESHOLD_DB, AR_steps_executed=0, QKD_evaluations=0,
                new_reference_shape_yx=[50, 400], window_shape_tyx=[3, 50, 50],
                temporal_law='G_t(x,y)=G_ref(x-v_x*t,y); frozen reference, no AR innovations',
                tau_c_parameter='Inherited but unused: no AR recursion in this illustration',
                half_cell_window='At t=300s, 1500m=37.5 cells; exact spectral latent evaluation, then nonlinear mapping',
                coordinate_convention='Reference coordinates; observation window maps rightward as cloud wind is leftward',
                binary_semantics='0 below 0.1dB; 1 at/above threshold. Not validated SKR availability',
                CLWC_semantics='Uncalibrated Gaussian-derived surrogate, not a measured cloud',
                geometry='Vertical reference slab only; not HAP-UAV ray tracing',
                spectral_boundary=domain.boundary_receipt(),
                statistics=dict(clwc_max_mg_m3=float(liquid.max()*1000),
                    mean_attenuation_db=float(a.mean()), max_attenuation_db=float(a.max()),
                    minimum_physical_transmittance=float(t.min()),
                    diagnostic_above_threshold_fraction=float(b.mean())))
    assert info['spectral_boundary']['status'] == 'CURRENTLY_VERIFIED_PASS'
    return arrays, info, domain, coefficients


def generate(out):
    out.mkdir(parents=True, exist_ok=False)
    names = ['src/ibrahim_stationary_cloud.py', 'src/ibrahim_continuous_attenuation.py',
             'configs/ibrahim_stationary_cloud.json', 'configs/ibrahim_continuous_attenuation.json',
             'results/ibrahim_stationary_cloud_20261111/cloud_fields.npz']
    inputs = {name: sha(ROOT / name) for name in names}
    arrays, info, _, _ = build_arrays()
    (out / 'generation_producer.py').write_bytes(Path(__file__).read_bytes())
    np.savez_compressed(out / 'panorama.npz', **arrays)
    info['input_hashes'] = inputs
    info['generation_producer_sha256'] = sha(Path(__file__))
    save(out / 'metadata.json', info)
    for name, digest in inputs.items():
        assert sha(ROOT / name) == digest, name


def render(out, receipt_directory=None):
    info = json.loads((out / 'metadata.json').read_text())
    with np.load(out / 'panorama.npz', allow_pickle=False) as data:
        liquid = data['clwc_g_m3'] * 1000
        a, t, b = data['attenuation_db'], data['physical_transmittance'], data['binary_classification']
        origins, times = data['window_origin_x_m'], data['window_time_s']
    assert liquid.shape == b.shape == (50, 400) and np.isfinite(liquid).all()
    np.testing.assert_array_equal(b, (a >= THRESHOLD_DB).astype(np.uint8))
    np.testing.assert_allclose(t, 10 ** (-a / 10), rtol=1e-15, atol=0)
    plt.rcParams.update({'font.family': 'Times New Roman', 'font.size': 8,
        'mathtext.fontset': 'stix', 'pdf.fonttype': 42, 'ps.fonttype': 42,
        'axes.linewidth': .6, 'savefig.facecolor': 'white'})
    fig = plt.figure(figsize=(7.2, 3.25), facecolor='white')
    fig.text(.10, .905, '(a) CLWC', fontsize=9, fontweight='bold')
    fig.text(.10, .555, '(b) Diagnostic binary ($A_{\\rm th}=0.1$ dB)', fontsize=9, fontweight='bold')
    axes = [fig.add_axes([.10, y, .74, .74 * 7.2 / 3.25 / 8]) for y in [.64, .25]]
    x, y = np.arange(401)*40, np.arange(51)*40
    maximum = float(np.ceil(liquid.max()/25)*25)
    cloud = axes[0].pcolormesh(x, y, liquid, cmap='YlGnBu', vmin=0, vmax=maximum,
                               shading='flat', rasterized=False)
    binary_colors = ['#eaf2f8', '#226a9a']
    axes[1].pcolormesh(x, y, b, cmap=ListedColormap(binary_colors),
                       norm=BoundaryNorm([-.5, .5, 1.5], 2), shading='flat', rasterized=False)
    for ax in axes:
        ax.set(xlim=(0, 16000), ylim=(0, 2000), aspect='equal',
               xticks=np.arange(0, 16001, 2000), yticks=[0, 1000, 2000])
        ax.set_xlabel('$x$ (m)', labelpad=1)
        ax.set_ylabel('$y$ (m)', labelpad=2)
        ax.tick_params(length=2, width=.5, pad=1.5, labelsize=7)
        for origin, time in zip(origins, times):
            ax.add_patch(Rectangle((origin, 0), 2000, 2000, fill=False,
                                   edgecolor='#c51c30', linewidth=.85, clip_on=False))
            ax.text(origin+1000, 2180, f'$t={time:g}$ s', ha='center',
                    va='bottom', color='#c51c30', fontsize=8, clip_on=False)
    fig.text(.55, .905, 'Sampling shift', ha='left', fontsize=8)
    axes[0].annotate('', xy=(.825, .913), xytext=(.69, .913), xycoords=fig.transFigure,
                     textcoords=fig.transFigure, arrowprops={'arrowstyle': '->', 'lw': .8})
    cax = fig.add_axes([.87, .64, .013, .74 * 7.2 / 3.25 / 8])
    cb = fig.colorbar(cloud, cax=cax)
    cb.set_label('CLWC (mg/m$^3$)', labelpad=3)
    cb.ax.tick_params(length=2, width=.5, pad=2, labelsize=7)
    cb.solids.set_rasterized(False)
    axes[1].legend(handles=[Patch(facecolor=binary_colors[1], label='$b=1$'),
                           Patch(facecolor=binary_colors[0], edgecolor='#999999', label='$b=0$')],
                   loc='upper left', bbox_to_anchor=(1.005, 1.03), frameon=False,
                   fontsize=7, handlelength=1.1, handletextpad=.5, borderaxespad=0)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for text in fig.texts:
        box = text.get_window_extent(renderer)
        assert fig.bbox.contains(box.x0, box.y0) and fig.bbox.contains(box.x1, box.y1)
    for ax in axes:
        assert ax.get_aspect() == 1 and ax.get_xlim() == (0, 16000)
    figure_dir = ROOT / 'figures'
    pdf, png = (figure_dir / (STEM + suffix) for suffix in ['.pdf', '.png'])
    fig.savefig(pdf, metadata={'Title': 'Extended cloud reference and diagnostic binary map',
                               'Subject': CAPTION, 'Creator': Path(__file__).name})
    fig.savefig(png, dpi=400)
    plt.close(fig)
    (figure_dir / (STEM + '.caption.txt')).write_bytes((CAPTION + '\n').encode())
    receipt = dict(status='CURRENTLY_VERIFIED_PASS', scope=info['scope'],
        source_npz=(out / 'panorama.npz').relative_to(ROOT).as_posix(),
        source_sha256=sha(out / 'panorama.npz'), producer=Path(__file__).relative_to(ROOT).as_posix(),
        producer_sha256=sha(Path(__file__)), page_inches=[7.2, 3.25], PNG_dpi=400,
        time_s=times.tolist(), window_origins_m=origins.tolist(), colorbar_max_mg_m3=maximum,
        color_style=dict(CLWC='YlGnBu', binary_colors=binary_colors),
        output_hashes={p.name: sha(p) for p in [pdf, png]}, caption=CAPTION,
        old_1000_frame_dataset_reused=False, old_data_modified=False,
        reference_arrow='Rightward sampling offsets; physical wind leftward',
        reproduction=f'.venv/Scripts/python.exe -X utf8 -B scripts/{Path(__file__).name} --render-only --output {out.relative_to(ROOT).as_posix()}'
            + (f' --receipt-directory {receipt_directory.relative_to(ROOT).as_posix()}' if receipt_directory else ''))
    save(figure_dir / (STEM + '.provenance.json'), receipt)
    save((receipt_directory or out) / 'render_receipt.json', receipt)
    print(json.dumps(dict(scope=info['scope'], statistics=info['statistics'],
                         figure=str(pdf), window_origins_m=origins.tolist()), indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'results/cloud_panorama_16km_20261115_v2')
    parser.add_argument('--render-only', action='store_true')
    parser.add_argument('--receipt-directory', type=Path, help='Separate receipts for presentation-only redraws')
    args = parser.parse_args()
    out = args.output.resolve()
    if not args.render_only:
        generate(out)
    receipt_directory = args.receipt_directory.resolve() if args.receipt_directory else None
    if receipt_directory:
        receipt_directory.mkdir(parents=True, exist_ok=True)
    render(out, receipt_directory)
