"""Read-only data, provenance and export verification for the new panorama."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path.insert(0, str(ROOT))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def verify():
    manifest = load(OUT / 'artifact_hashes.json')
    for name, digest in manifest.items():
        assert sha(OUT / name) == digest, name
    info = load(OUT / 'metadata.json')
    for name, digest in info['input_hashes'].items():
        assert sha(ROOT / name) == digest, name
    assert sha(OUT / 'generation_producer.py') == info['generation_producer_sha256']
    from scripts.build_cloud_panorama_16km import build_arrays
    replay, _, _, _ = build_arrays()
    with np.load(OUT / 'panorama.npz', allow_pickle=False) as saved:
        assert set(saved.files) == set(replay)
        for name in replay:
            np.testing.assert_array_equal(saved[name], replay[name])
        assert saved['gaussian'].shape == (50, 400)
        assert saved['window_gaussian'].shape == (3, 50, 50)
        for prefix in ['', 'window_']:
            a, t, b = [saved[prefix+k] for k in
                       ['attenuation_db', 'physical_transmittance', 'binary_classification']]
            np.testing.assert_array_equal(b, (a >= .1).astype(np.uint8))
            np.testing.assert_allclose(t, 10**(-a/10), atol=0, rtol=1e-15)
            assert np.all(t > 0)
    receipt = load(OUT / 'render_receipt.json')
    assert sha(OUT / 'panorama.npz') == receipt['source_sha256']
    assert sha(ROOT / receipt['producer']) == receipt['producer_sha256']
    assert sha(ROOT / 'tests/test_cloud_panorama_16km.py') == load(OUT / 'test_producer.json')['sha256']
    stem = 'figure_A_gaussian_and_binary_qkd'
    figure_dir = ROOT / 'figures'
    for name, digest in receipt['output_hashes'].items():
        assert sha(figure_dir / name) == digest, name
    assert sha(figure_dir / (stem+'.provenance.json')) == sha(OUT / 'render_receipt.json')
    with Image.open(figure_dir / (stem+'.png')) as png:
        assert png.size == (2880, 1300)
        assert all(abs(d-400) < .1 for d in png.info['dpi'])
    pdf_code = '''import json,sys
from pypdf import PdfReader
r=PdfReader(sys.argv[1]);p=r.pages[0];fonts=[]
for f in p['/Resources']['/Font'].get_object().values():
 f=f.get_object();name=str(f['/BaseFont'])
 if '/DescendantFonts' in f:f=f['/DescendantFonts'][0].get_object()
 d=f['/FontDescriptor'].get_object();fonts.append(dict(name=name,embedded=any(k in d for k in ['/FontFile','/FontFile2','/FontFile3'])))
print(json.dumps(dict(pages=len(r.pages),images=len(p.images),fonts=fonts,size_inches=[float(p.mediabox.width)/72,float(p.mediabox.height)/72],subject=r.metadata.subject)))
'''
    pdf = json.loads(subprocess.check_output(['python', '-B', '-c', pdf_code,
                                              str(figure_dir / (stem+'.pdf'))], text=True))
    assert pdf['pages'] == 1 and pdf['images'] == 0 and all(f['embedded'] for f in pdf['fonts'])
    np.testing.assert_allclose(pdf['size_inches'], [7.2, 3.25], atol=1e-12, rtol=0)
    assert pdf['subject'] == receipt['caption'] == (figure_dir / (stem+'.caption.txt')).read_text().strip()
    tests = load(OUT / 'test_scope.json')
    assert tests['status'] == 'CURRENTLY_VERIFIED_PASS' and tests['tests_run'] == 74
    assert tests['failures'] == tests['errors'] == 0
    assert load(OUT / 'visual_review.json')['status'] == 'CURRENTLY_VERIFIED_PASS'
    previous = load(OUT / 'previous_binary_verification.json')
    assert previous['status'] == 'CURRENTLY_VERIFIED_PASS' and previous['old_files_unchanged'] == 2011
    assert info['AR_steps_executed'] == info['QKD_evaluations'] == 0
    return dict(status='CURRENTLY_VERIFIED_PASS', scope=info['scope'],
        artifacts_checked=len(manifest), exact_replay_arrays=len(replay),
        panorama_shape_yx=[50, 400], window_shape_tyx=[3, 50, 50],
        window_time_s=[0, 300, 1000], window_origins_m=[0, 1500, 5000],
        scoped_tests=74, full_repository_suite='NOT_RUN', old_files_unchanged=2011,
        PDF=pdf, official_QKD_threshold_validated=False)


if __name__ == '__main__':
    print(json.dumps(verify(), indent=2))
