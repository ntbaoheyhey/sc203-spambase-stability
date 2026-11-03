"""Conservative prose checks; statistical co-location is not scientific validation."""
import re
import math


CLAIM = re.compile(r'\b(?:improv\w*|hurt\w*|outperform\w*|benefit\w*|significantly|'
                   r'help(?:s|ed|ing)?|harm(?:s|ed|ing)?)\b|cải thiện|có ý nghĩa thống kê', re.I)
NEGATIVE = re.compile(r'\b(?:hurt\w*|harm(?:s|ed|ing)?)\b', re.I)
NUM = r'[-+]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][-+]?\d+)?'
CI = re.compile(r'\b(?:CI|confidence interval)\s*[:=]?\s*[\[(]\s*('
                + NUM + r')\s*,\s*(' + NUM + r')\s*[\])]', re.I)
HOLM = re.compile(r'\b(?:Holm(?:[- ]adjusted)?\s+p|p[_ ]?Holm|p\s*\(Holm\)|'
                  r'p\s+(?:hiệu chỉnh\s+)?Holm)\s*(=|<|≤|<=)\s*(' + NUM + r')', re.I)


def claim_scan(text):
    """Require one numeric CI and Holm p in the same sentence as a claim.

    Reject zero-crossing, opposite-sign or reversed intervals, invalid p-values,
    and ambiguous multiple claims. Wrapped lines and decimal points are safe.
    This checks reporting syntax, not endpoint matching, provenance, song
    independence, causal interpretation or confirmatory eligibility.
    """
    text = re.sub(r'(?<!\\)%[^\n]*', '', text) if r'\begin{document}' in text else text
    text = text.replace('−', '-').replace(r'\%', '%').replace('$', '')
    failures = []
    for sentence in re.split(r'(?<=[.!?])\s+|\n\s*\n', text):
        sentence = ' '.join(sentence.split())
        claims = list(CLAIM.finditer(sentence))
        if not claims:
            continue
        intervals, ps = list(CI.finditer(sentence)), list(HOLM.finditer(sentence))
        reason = None
        directions = [c for c in claims if c.group().lower() != 'significantly']
        if len(directions) > 1 or len(intervals) != 1 or len(ps) != 1:
            reason = 'Require one unambiguous claim, numeric CI and Holm-adjusted p in the same sentence'
        else:
            low, high = map(float, intervals[0].groups())
            operator, raw_p = ps[0].groups()
            p = float(raw_p)
            valid_p = 0 <= p < .05 or (operator == '<' and p == .05)
            valid_p = valid_p and not (operator == '<' and p <= 0)
            negative = bool(NEGATIVE.search(sentence))
            directional_ci = high < 0 if negative else low > 0
            if not directions:
                directional_ci = high < 0 or low > 0
            if not (all(map(math.isfinite, [low, high, p])) and low <= high and directional_ci and valid_p):
                reason = 'CI must exclude zero in the stated direction and Holm-adjusted p must be below 0.05'
        if reason:
            failures.append(dict(sentence=sentence, reason=reason))
    return failures


def limitations_audit(outputs, facts):
    """Check reviewed disclosures in their own sections, never elsewhere in a report.

    Patterns encode this retrospective report's known boundaries, not a general
    truth detector. CSV reconstruction and Word equivalence remain required.
    """
    nval, ntest, positive = (re.escape(facts[key]['display']) for key in
                            ['val_all_n', 'test_all_n', 'val_all_positive'])
    val_mean, test_mean = (re.escape(facts[key]['display']) for key in
                           ['val_all_mean', 'test_all_mean'])
    schemas = {
        'main.tex': {
            'sections': (r'\\begin\{abstract\}(.*?)\\end\{abstract\}',
                         r'\\section\*\{Limitations\}(.*?)(?=\\section|\\end\{document\})'),
            'abstract': {
                'validation_count': rf'{positive}/{nval} validation clips',
                'exploratory': r'retrospective and exploratory',
                'underpowered': r'study is underpowered',
                'confirmation_blocked': r'confirmatory evaluation remains BLOCKED',
                'validation_csv_mean': rf'mean was {val_mean} dB on {nval} validation clips',
                'test_csv_mean': rf'pilot test mean was {test_mean} dB on {ntest} clips',
            },
            'limitations': {
                'sample_size': rf'{nval} validation clips and {ntest} already-observed pilot test clips',
                'underpowered': r'small and underpowered',
                'pretrained_no_training': r'pretrained checkpoints, with no training in this study',
                'cpu_only': r'inference were CPU-only',
                'synthetic_vs_real': r'synthetic noise and reverberation grid has not been run on a research cohort; synthetic degradations cannot establish behavior on real recordings',
                'no_listening': r'There was no listening test',
                'song_identity': r'Song identities remain unverified; independence and cross-split song overlap are unknown',
                'contamination': r'Pretraining contamination remains unresolved; overlap with checkpoint training songs cannot be ruled out',
            },
        },
        'report.vi.md': {
            'sections': (r'## Tóm tắt\n(.*?)(?=\n## )', r'## Hạn chế\n(.*?)(?=\n## )'),
            'abstract': {
                'validation_count': rf'{positive}/{nval} clip validation',
                'exploratory': r'hồi cứu và thăm dò',
                'underpowered': r'Nghiên cứu underpowered',
                'confirmation_blocked': r'xác nhận vẫn BLOCKED',
                'validation_csv_mean': rf'validation là {val_mean} dB với {nval} clip',
                'test_csv_mean': rf'Pilot test đã được xem có trung bình {test_mean} dB với {ntest} clip',
            },
            'limitations': {
                'sample_size': rf'{nval} clip validation và {ntest} clip pilot test đã xem',
                'underpowered': r'Mẫu nhỏ và underpowered',
                'pretrained_no_training': r'checkpoint pretrained, không huấn luyện',
                'cpu_only': r'chỉ chạy CPU',
                'synthetic_vs_real': r'Lưới nhiễu và vang tổng hợp dự kiến chưa chạy trên cohort nghiên cứu; suy hao tổng hợp không chứng minh hành vi trên ghi âm thật',
                'no_listening': r'Chưa có nghiên cứu nghe',
                'song_identity': r'Song ID chưa xác minh nên chưa biết tính độc lập và trùng bài giữa split',
                'contamination': r'Contamination từ pretraining chưa giải quyết; chưa loại trừ trùng bài với dữ liệu huấn luyện checkpoint',
            },
        },
    }
    checks = []
    for name, schema in schemas.items():
        for section, pattern in zip(['abstract', 'limitations'], schema['sections']):
            match = re.search(pattern, outputs.get(name, ''), re.S)
            body = ' '.join(match[1].split()) if match else ''
            requirements = dict(schema[section])
            for key, required in requirements.items():
                evidence = re.search(required, body)
                checks.append(dict(artifact=name, section=section, check=key,
                                   passed=bool(evidence), evidence=evidence[0] if evidence else None))
    return checks
