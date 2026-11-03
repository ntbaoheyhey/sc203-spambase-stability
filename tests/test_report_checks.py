import runpy
from pathlib import Path

import pytest

from msr_lab.report_checks import claim_scan


@pytest.mark.parametrize('text', [
    'Restoration helps music.',
    'Restoration improves SI-SDR (CI [0.1, 0.8], p=0.01).',
    'Restoration hurts vocals (Holm-adjusted p=0.01).',
    'Restoration helps vocals (CI [-0.1, 0.8], Holm-adjusted p=0.01).',
    'Restoration helps vocals (CI [0.1, 0.8], Holm-adjusted p=0.2).',
    'Restoration helps vocals (CI [0.1, 0.8], Holm-adjusted p=0.05).',
    'Restoration helps vocals (CI [0.1, 0.8], Holm-adjusted p<=0.05).',
    'Restoration hurts vocals (CI [0.1, 0.8], Holm-adjusted p=0.01).',
    'Restoration helps vocals (CI [0.8, 0.1], Holm-adjusted p=0.01).',
    'Restoration helps vocals (CI [0.1, 1e309], Holm-adjusted p=0.01).',
    'Restoration helps vocals (CI [0.1, 0.8], Holm-adjusted p=-0.1).',
    'Restoration helps vocals (CI [0.1, 0.8], Holm-adjusted p<0).',
    'Restoration helps vocals. A different contrast has CI [0.1, 0.8], Holm-adjusted p=0.01.',
    'Restoration helps vocals and hurts bass (CI [0.1, 0.8], Holm-adjusted p=0.01).',
    'Phục hồi cải thiện chất lượng (CI [0.1, 0.8], p=0.01).',
])
def test_unsupported_directional_claims_fail(text):
    assert claim_scan(text)


@pytest.mark.parametrize('text', [
    'Restoration improves SI-SDR (CI [0.1, 0.8], Holm-adjusted p=0.01).',
    'Restoration helps vocals (CI [0.1, 0.8], Holm-adjusted p<0.05).',
    'Restoration hurts vocals (CI [−0.8, −0.1], Holm p=0.01).',
    'Restoration improves SI-SDR\n(CI [0.1, 0.8], Holm-adjusted p=1e-2).',
    'Restoration improves significantly (CI [.1, .8], p_Holm=.01).',
    'The contrast is significantly different (CI [-.8, -.1], p (Holm)=.01).',
    'Phục hồi cải thiện chất lượng (CI [0.1, 0.8], p hiệu chỉnh Holm=0.01).',
    r'\begin{document} Restoration helps vocals (95\% CI [0.1, 0.8], Holm-adjusted p=0.01).',
])
def test_same_sentence_statistical_reporting_passes_without_proving_confirmation(text):
    assert not claim_scan(text)


def test_cli_exit_codes_include_a_failing_example(tmp_path, capsys):
    main = runpy.run_path(str(Path(__file__).parents[1] / 'scripts/v3/check_claims.py'))['main']
    source = tmp_path / 'report.md'
    source.write_text('Restoration helps vocals without statistical evidence.')
    assert main([str(source)]) == 1
    assert 'Holm-adjusted' in capsys.readouterr().out
    source.write_text('The observed mean difference remains exploratory.')
    assert main([str(source)]) == 0
    source.unlink()
    assert main([str(source)]) == 1
    assert main([]) == 0
