#!/usr/bin/env python3
"""Align the known script to the delivered voice track using its real pauses."""
import json, re, subprocess

WAV = '/workspace/amo/ma/voice.wav'

SENTENCES = [
    "مدير سأل موظف سؤال مستفز قدام الكل.",
    "الموظف ما ردّش.",
    "سكت تلات ثواني، وبص في عينه.",
    "المدير نفسه هو اللي اتوتر، وبدأ يبرر سؤاله.",
    "تلات ثواني بيدّوا عقلك وقت يرتب الكلام،",
    "وبتخلي اللي قدامك يراجع نفسه.",
    "اسكت تلات ثواني… وخد نفس… ورد بهدوء.",
]

CHUNKS = [
    (0, 'مدير سأل موظف', 'مدير'),
    (0, 'سؤال مستفز قدام الكل', 'مستفز'),
    (1, 'الموظف ما ردّش', 'ردّش'),
    (2, 'سكت تلات ثواني', 'تلات'),
    (2, 'وبص في عينه', 'عينه'),
    (3, 'المدير نفسه هو اللي اتوتر', 'اتوتر'),
    (3, 'وبدأ يبرر سؤاله', 'يبرر'),
    (4, 'تلات ثواني بيدّوا عقلك', 'تلات'),
    (4, 'وقت يرتب الكلام', 'يرتب'),
    (5, 'وبتخلي اللي قدامك', 'قدامك'),
    (5, 'يراجع نفسه', 'نفسه'),
    (6, 'اسكت تلات ثواني', 'تلات'),
    (6, 'وخد نفس', 'نفس'),
    (6, 'ورد بهدوء', 'بهدوء'),
]

def speech_regions(path):
    out = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path,
                          '-af', 'silencedetect=noise=-33dB:d=0.15', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                '-of', 'default=nw=1:nk=1', path],
                               capture_output=True, text=True).stdout.strip())
    sil, st = [], None
    for line in out.splitlines():
        m = re.search(r'silence_start: ([\d.]+)', line)
        if m: st = float(m.group(1))
        m = re.search(r'silence_end: ([\d.]+)', line)
        if m and st is not None:
            sil.append((st, float(m.group(1)))); st = None
    if st is not None: sil.append((st, dur))
    regs, cur = [], 0.0
    for a, b in sil:
        if a - cur > 0.08: regs.append((cur, a))
        cur = b
    if dur - cur > 0.08: regs.append((cur, dur))
    return regs, dur

def ww(w):
    return max(1.0, len(re.sub(r'[^\u0621-\u064A]', '', w)))

def main():
    regs, dur = speech_regions(WAV)
    sents = [s.split() for s in SENTENCES]
    R, S = len(regs), len(sents)
    wt = [sum(ww(w) for w in s) for s in sents]
    tot_w, tot_d = sum(wt), sum(b - a for a, b in regs)
    INF = 1e18
    dp = [[INF] * (R + 1) for _ in range(S + 1)]
    bk = [[-1] * (R + 1) for _ in range(S + 1)]
    dp[0][0] = 0.0
    for s in range(1, S + 1):
        for r in range(1, R + 1):
            for k in range(s - 1, r):
                if dp[s - 1][k] >= INF: continue
                d = sum(regs[j][1] - regs[j][0] for j in range(k, r))
                exp = tot_d * wt[s - 1] / tot_w
                c = dp[s - 1][k] + (d - exp) ** 2 / max(exp, 1e-6)
                if c < dp[s][r]: dp[s][r] = c; bk[s][r] = k
    groups, r = [], R
    for s in range(S, 0, -1):
        k = bk[s][r]; groups.append((k, r)); r = k
    groups.reverse()
    words = []
    for si, (k, r) in enumerate(groups):
        sregs = regs[k:r]
        sw = [ww(w) for w in sents[si]]
        cw = [0.0]
        for x in sw: cw.append(cw[-1] + x)
        tw = cw[-1]; sd = sum(b - a for a, b in sregs)
        def to_time(f):
            tgt = f * sd; acc = 0.0
            for a, b in sregs:
                L = b - a
                if tgt <= acc + L: return a + (tgt - acc)
                acc += L
            return sregs[-1][1]
        for i, w in enumerate(sents[si]):
            words.append({'w': w, 's': to_time(cw[i] / tw), 'e': to_time(cw[i + 1] / tw), 'sent': si})
    # sanity
    for si in range(S):
        ws = [x for x in words if x['sent'] == si]
        d = ws[-1]['e'] - ws[0]['s']
        print('S%d %5.2f-%5.2f  %4.1f chars/s  %s' % (si, ws[0]['s'], ws[-1]['e'],
              len(' '.join(SENTENCES[si].split())) / max(d, .01), SENTENCES[si][:34]))
    cues = []
    for si, text, hl in CHUNKS:
        sw = [x for x in words if x['sent'] == si]
        off = 0
        for (a, b, c) in CHUNKS:
            if a == si and b != text and CHUNKS.index((a, b, c)) < CHUNKS.index((si, text, hl)):
                off += len(b.split())
        want = len(text.split())
        seg = sw[off:off + want]
        if len(seg) != want:
            print('WARN', text, len(seg), want); continue
        cues.append([round(seg[0]['s'], 3), round(seg[-1]['e'], 3), text, hl,
                     [[x['w'], round(x['s'], 3)] for x in seg]])
    for i in range(len(cues) - 1):
        if cues[i][1] > cues[i + 1][0] - 0.02:
            cues[i][1] = round(cues[i + 1][0] - 0.02, 3)
    for i, c in enumerate(cues):
        c[1] = round(c[1] + (0.10 if i < len(cues) - 1 else 0.30), 3)
    json.dump(cues, open('/workspace/amo/ma/cues_ma.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    for c in cues: print('%6.2f %6.2f  %s' % (c[0], c[1], c[2]))

    def find(sub, occ=0):
        n = 0
        for x in words:
            if sub in x['w']:
                if n == occ: return x
                n += 1
        return None
    t_skat = find('سكت')['s']
    t_aini = find('وبص')['s']
    t_taw = find('اتوتر')['s']
    t_tlat2 = find('تلات', 1)['s']
    t_rej = find('يراجع')['s']
    t_s5 = [x for x in words if x['sent'] == 5][0]['s']
    t_skot2 = find('اسكت')['s']
    t_end = find('بهدوء')['e']
    sc = {
        'A':  [0.0, round(t_skat - 0.12, 3)],
        'B':  [round(t_skat - 0.12, 3), round(t_aini + 1.05, 3)],
        'C':  [round(t_aini + 1.05, 3), round(t_tlat2 - 0.35, 3)],
        'D':  [round(t_tlat2 - 0.35, 3), round(t_s5 - 0.35, 3)],
        'E1': [round(t_s5 - 0.35, 3), round(t_skot2 - 0.30, 3)],
        'E2': [round(t_skot2 - 0.30, 3), round(t_end + 0.45, 3)],
        'F':  [round(t_end + 0.45, 3), round(t_end + 3.1, 3)],
        'cd': [round(t_skat + 0.10, 3), round(t_skat + 2.10, 3)],
        'DUR': round(t_end + 3.1, 3),
        't_aini': round(t_aini, 3), 't_taw': round(t_taw, 3),
        't_skat': round(t_skat, 3), 't_skot2': round(t_skot2, 3),
    }
    json.dump(sc, open('/workspace/amo/ma/scenes_ma.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print(json.dumps(sc, ensure_ascii=False))

main()
