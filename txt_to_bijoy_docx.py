# -*- coding: utf-8 -*-
"""
Unicode Bangla  ->  Bijoy Classic (SutonnyMJ / ANSI) converter.

Handles:
  * i-kar / e-kar / oi-kar / o-kar / ou-kar moving in FRONT of the cluster
  * reph (র্) moving AFTER the cluster
  * ya-phala / ra-phala / ba-phala
  * precomposed conjunct glyphs (ক্ষ, জ্ঞ, ম্প, দ্ধ ...)
  * decomposed nukta forms (ড + ় -> ড়)

Output characters are the cp1252 characters that SutonnyMJ expects,
so the result must be shown in the font "SutonnyMJ".
"""
import re

H = '\u09cd'  # hasanta

# ---------------------------------------------------------------- basic letters
VOWELS = {
    'অ': 'A', 'আ': 'Av', 'ই': 'B', 'ঈ': 'C', 'উ': 'D', 'ঊ': 'E',
    'ঋ': 'F', 'এ': 'G', 'ঐ': 'H', 'ও': 'I', 'ঔ': 'J',
}
CONS = {
    'ক': 'K', 'খ': 'L', 'গ': 'M', 'ঘ': 'N', 'ঙ': 'O',
    'চ': 'P', 'ছ': 'Q', 'জ': 'R', 'ঝ': 'S', 'ঞ': 'T',
    'ট': 'U', 'ঠ': 'V', 'ড': 'W', 'ঢ': 'X', 'ণ': 'Y',
    'ত': 'Z', 'থ': '_', 'দ': '`', 'ধ': 'a', 'ন': 'b',
    'প': 'c', 'ফ': 'd', 'ব': 'e', 'ভ': 'f', 'ম': 'g',
    'য': 'h', 'র': 'i', 'ল': 'j', 'শ': 'k', 'ষ': 'l',
    'স': 'm', 'হ': 'n', '\u09dc': 'o', '\u09dd': 'p', '\u09df': 'q', 'ৎ': 'r',
}
MODIFIERS = {'ং': 's', 'ঃ': 't', 'ঁ': 'u'}
DIGITS = {c: str(i) for i, c in enumerate('০১২৩৪৫৬৭৮৯')}

REPH = '\u00a9'      # ©
YA_PHALA = '\u00a8'  # ¨
RA_PHALA = '\u00aa'  # ª
RA_PHALA_BHA = '\u00ab'  # «  (ভ, হ, ফ এর নিচে)
RA_PHALA_STEM = '\u00d6'  # Ö  (প, গ, শ এর নিচে)
BA_PHALA = '\u00a1'  # ¡
HASANTA = '&'

# ---------------------------------------------------------------- conjuncts
# (Unicode cluster)  ->  Bijoy glyph string
FULL = {
    # --- ক
    'ক্ক': '\u00b0', 'ক্ট': '\u00b1', 'ক্ত': '\u00b3', 'ক্র': '\u00b5',
    'ক্ষ': '\u00ff',
    # --- ঙ
    'ঙ্ক': '\u00bc', 'ঙ্গ': '\u00bd',
    # --- ঞ
    'ঞ্চ': '\u00c2', 'ঞ্জ': '\u00c4',
    # --- নতুন (আপনার দেওয়া সংশোধন)
    'প্প': '\u00e0', 'ণ্ট': '\u00c8', 'শ্ল': 'k\u00f8',
    'ল্ল': 'j\u00f8',
    'ক্স': '\u00b7',
    'ন্ব': '\u0161^',
    'শ্চ': '\u00f0', 'ম্ম': '\u00a4\u00a7', 'স্প': '\u00af\u00fa', 'দ্ভ': '\u2122\u00a2',
    'ত্ম': 'Z\u00a5', 'দ্ম': '`\u00a5',
    'ষ্ক': '\u00ae\u2039',
    # --- চ
    'চ্ছ': '\u201dQ', 'চ্চ': '\u201dP',
    # --- জ
    'জ্ঞ': '\u00c1',
    # --- ট
    'ট্ট': '\u00c6', 'ট্র': 'U\u00aa',
    # --- ণ
    'ণ্ড': '\u00d0',
    # --- ত
    'ত্ত': '\u00cb', 'ত্ত্ব': '\u00cb\u00a1', 'ত্র': '\u00ce', 'ত্ব': 'Z\u00a1',
    # --- দ
    'দ্দ': '\u00cf', 'দ্ধ': '\u00d7', 'দ্ব': '\u00d8', 'দ্র': '`\u00aa',
    # --- ন
    'ন্ত': '\u0161\u00cd', 'ন্ত্র': '\u0161\u00bf', 'ন্ড': '\u00db',
    'ন্ন': 'b\u0153', 'ন্ট': '\u203aU',
    'ন্দ': '\u203a`', 'ন্ধ': '\u00dc', 'ন্দ্ব': '\u203a\u00d8',
    'ন্ট্র': '\u203aU\u00aa', 'ন্স': '\u00dd',
    # --- প
    'প্র': 'c\u00d6', 'প্ত': '\u00df', 'ম্প্র': '\u00a4c\u00d6',
    # --- ব
    'ব্দ': '\u00e3',
    # --- ম
    'ম্প': '\u00a4\u00fa', 'ম্ভ': '\u00a4\u00a2', 'ম্ন': 'g\u0153',
    'ম্ব': '\u00a4^',
    # --- ল
    'ল্প': '\u00ed',
    # --- শ
    'শ্ন': 'k\u0153', 'শ্ব': 'k\u00a6', 'শ্র': 'k\u00d6',
    # --- ষ
    'ষ্ট': '\u00f3', 'ষ্ঠ': '\u00f4', 'ষ্ট্র': '\u00f3\u00aa', 'ষ্ট্য': '\u00f3\u00a8',
    'ষ্প': '\u00ae\u00fa',
    # --- স
    'স্ট': '\u00f7', 'স্ত': '\u00af\u00cd', 'স্ত্র': '\u00af\u00bf',
    'স্থ': '\u00af\u2019', 'স্ক': '\u00af\u2039', 'স্ব': '\u00af^',
    'স্ম': '\u00af\u00a7'.replace('\u00af', '\u00af'), 'স্ফ': '\u00afd',
    # --- হ
    'হ্ন': '\u00fd', 'হ্র': 'n\u00ab',
    # --- গ
    'গ্র': 'M\u00d6',
}
# সম্ম / স্ম  — "¯§"  (স্ half + ম-phala glyph)
FULL['স্ম'] = '\u00af\u00a7'

# ----------------------------------------------------------- special vowel combos
# (consonant , kar) -> single glyph / variant
SPECIAL_U = {            # ু
    'গ': '\u00b8', 'শ': '\u00ef', 'হ': '\u00fb', 'র': 'i\u00e6',
}
SPECIAL_UU = {           # ূ
    'র': 'i\u0192',
}
U_AFTER = {'Z': 'z', '\u00ff': 'z', 'K': 'z', '\u2039': 'z', 'P': 'z'}   # ত, ক্ষ, ক, স্ক এর পরে ু = "z"   # ত / ক্ষ এর পরে ু = "z"

KRI_AFTER = {'\u00d8': '\u201e', 'e': '\u201e'}   # দ্ব (Ø), ব (e) এর পরে ৃ = "„"  (অন্য জায়গায় "…")

UNDER_KARS = {'ু', 'ূ', 'ৃ'}
KAR_PREFIX = {'ি': 'w', 'ে': '\u2021', 'ৈ': '\u02c6', 'ো': '\u2021', 'ৌ': '\u2021'}
# শব্দের শুরুতে (লাইনের শুরু / স্পেস / হাইফেন / ড্যাশ / ব্র্যাকেট ইত্যাদির পরে) আগের অক্ষরের
# মাত্রার সাথে জোড়ার কিছু নেই, তাই মাত্রাছাড়া কার ব্যবহার হয়।
KAR_PREFIX_START = {'ে': '\u2020', 'ৈ': '\u02c6', 'ো': '\u2020', 'ৌ': '\u2020'}


def _connects(prev):
    """True যদি আগের অক্ষর বাংলা বর্ণ/কার হয় (অর্থাৎ শব্দের মাঝখানে আছি)."""
    if not prev:
        return False
    o = ord(prev)
    if not (0x0980 <= o <= 0x09FF):
        return False
    return prev not in DIGITS and prev != '\u0964'


KAR_POST = {
    'া': 'v', 'ী': 'x', 'ো': 'v', 'ৌ': '\u0160',
}
KAR_UNDER = {'ু': 'y', 'ূ': '~', 'ৃ': '\u2026'}

CONS_SET = set(CONS)
ALL_KARS = set('ািীুূৃেৈোৌ')

fallback_log = {}   # cluster -> output (for report)
used_full = {}


def normalize(text: str) -> str:
    text = text.replace('\u09a1\u09bc', '\u09dc').replace('\u09a2\u09bc', '\u09dd')
    text = text.replace('\u09af\u09bc', '\u09df')
    text = text.replace('\u09c7\u09be', '\u09cb').replace('\u09c7\u09d7', '\u09cc')
    text = text.replace('\u09d7', '\u09cc') if False else text
    return text


def _ra_glyph(base_last: str) -> str:
    if base_last in ('প', 'গ', 'শ', 'ঘ'):
        return RA_PHALA_STEM
    if base_last in ('ভ', 'হ', 'ফ'):
        return RA_PHALA_BHA
    return RA_PHALA


def _simple_cluster(cons):
    """cons: list of consonant chars (no phala handling). returns glyph string."""
    if len(cons) == 1:
        return CONS[cons[0]]
    key = H.join(cons)
    if key in FULL:
        used_full[key] = FULL[key]
        return FULL[key]
    # longest-prefix match, rest joined by visible hasanta
    for k in range(len(cons) - 1, 1, -1):
        pk = H.join(cons[:k])
        if pk in FULL:
            used_full[pk] = FULL[pk]
            return FULL[pk] + HASANTA + _simple_cluster(cons[k:])
    out = CONS[cons[0]]
    for c in cons[1:]:
        out += HASANTA + CONS[c]
    fallback_log[key] = out
    return out


def cluster_to_bijoy(cons, reph, under_kar):
    """Return (core_string, special_used) for one consonant cluster.
    The under-kar (ু ূ ৃ) is placed here because its position depends on phala."""
    key = H.join(cons)
    # 1) whole cluster known (includes phala-containing ones)
    if len(cons) > 1 and key in FULL:
        used_full[key] = FULL[key]
        core = FULL[key]
        phala = ''
        base_glyph = core
    else:
        phala = ''
        base = list(cons)
        # trailing phalas (ra before ya if both)
        tail = []
        while len(base) > 1 and base[-1] in ('য', 'র', 'ব', 'ল') and not (H.join(base) in FULL):
            c = base[-1]
            if c == 'য':
                tail.append(YA_PHALA)
            elif c == 'র':
                tail.append(_ra_glyph(base[-2]))
            elif c == 'ব':
                # ba-phala only if the remainder isn't a conjunct needing special form
                if H.join(base[:-1] + ['ব']) in FULL:
                    break
                tail.append(BA_PHALA)
            else:  # ল-ফলা  ø  (ল্ল = j + ø  থেকে অনুমান)
                tail.append('\u00f8')
            base = base[:-1]
        phala = ''.join(reversed(tail))
        base_glyph = _simple_cluster(base)
        core = base_glyph
    # under kar position
    kar = ''
    if under_kar:
        if (not phala) and (not reph) and len(cons) == 1:
            sp = (SPECIAL_U if under_kar == 'ু' else SPECIAL_UU if under_kar == 'ূ' else {}).get(cons[0])
            if sp:
                return sp
        k = KAR_UNDER[under_kar]
        if under_kar == 'ু':
            last = core[-1:] if not phala else base_glyph[-1:]
            if last in U_AFTER:
                k = U_AFTER[last]
        elif under_kar == 'ৃ':
            last = core[-1:] if not phala else base_glyph[-1:]
            if last in KRI_AFTER:
                k = KRI_AFTER[last]
        kar = k
    if phala:
        out = base_glyph + kar + phala
        if reph:
            out += REPH
        return out
    out = core
    if reph:
        out += REPH
    return out + kar


def convert_bn(s: str, prev: str = '') -> str:
    """Convert a string of Unicode Bangla (letters, digits, danda) to Bijoy.
    prev = the character just before s in the original line ('' = line start)."""
    s = normalize(s)
    out = []
    i, n = 0, len(s)
    while i < n:
        ch = s[i]
        if ch in VOWELS:
            out.append(VOWELS[ch]); i += 1; continue
        if ch in DIGITS:
            out.append(DIGITS[ch]); i += 1; continue
        if ch in ('।',):
            out.append('|'); i += 1; continue
        if ch in CONS_SET:
            # ---- parse cluster
            cons = [ch]; j = i + 1
            while j + 1 < n and s[j] == H and s[j + 1] in CONS_SET:
                cons.append(s[j + 1]); j += 2
            dangling_hasanta = False
            if j < n and s[j] == H:
                dangling_hasanta = True; j += 1
            reph = False
            if len(cons) > 1 and cons[0] == 'র':
                reph = True; cons = cons[1:]
            # ---- marks after the cluster
            prev_ch = s[i - 1] if i > 0 else prev
            word_start = not _connects(prev_ch)
            prefix = ''; post = ''; under = None; mods = ''
            while j < n and (s[j] in ALL_KARS or s[j] in MODIFIERS):
                m = s[j]
                if m in KAR_PREFIX:
                    prefix += (KAR_PREFIX_START if word_start else KAR_PREFIX)[m] if m in KAR_PREFIX_START and m != 'ি' else KAR_PREFIX[m]
                if m in KAR_POST:
                    post += KAR_POST[m]
                if m in UNDER_KARS:
                    under = m
                if m in MODIFIERS:
                    mods += MODIFIERS[m]
                j += 1
            body = cluster_to_bijoy(cons, reph, under)
            if dangling_hasanta:
                body += HASANTA
            out.append(prefix + body + post + mods)
            i = j; continue
        if ch in MODIFIERS:
            out.append(MODIFIERS[ch]); i += 1; continue
        if ch in ALL_KARS:      # stray kar (rare)
            out.append(KAR_POST.get(ch) or KAR_UNDER.get(ch) or KAR_PREFIX.get(ch, '')); i += 1; continue
        if ch == H and i + 1 < n and s[i + 1] == 'য':
            # স্বরবর্ণ/অন্য কিছুর পরে ্য (যেমন অ্যান্ড) -> "&h" নয়, "¨"
            j = i + 2
            prev_ch = s[i - 2] if i >= 2 else prev
            word_start = not _connects(prev_ch)
            prefix = ''; post = ''; under = ''; mods = ''
            while j < n and (s[j] in ALL_KARS or s[j] in MODIFIERS):
                m = s[j]
                if m in KAR_PREFIX:
                    prefix += (KAR_PREFIX_START if word_start else KAR_PREFIX)[m] if m in KAR_PREFIX_START else KAR_PREFIX[m]
                if m in KAR_POST:
                    post += KAR_POST[m]
                if m in UNDER_KARS:
                    under = KAR_UNDER[m]
                if m in MODIFIERS:
                    mods += MODIFIERS[m]
                j += 1
            last = out.pop() if out else ''
            out.append(prefix + last + under + YA_PHALA + post + mods)
            i = j; continue
        if ch == H:
            out.append(HASANTA); i += 1; continue
        if ch in ('\u200c', '\u200d'):
            i += 1; continue
        out.append(ch); i += 1
    return ''.join(out)


# ------------------------------------------------------- script classification
def is_bn(ch):
    o = ord(ch)
    return 0x0980 <= o <= 0x09FF or o in (0x0964, 0x0965)


def split_runs(line: str):
    """Split a line into [(text, 'bn'|'en')] runs. 'bn' text is returned as
    already-converted Bijoy; 'en' text stays as is (Times New Roman)."""
    line = normalize(line)
    # 1) class per char
    cls = []
    for ch in line:
        if is_bn(ch):
            cls.append('bn')
        elif ch.isascii() and (ch.isalpha() or ch.isdigit()):
            cls.append('en')
        elif ch.isascii():
            cls.append('neutral')          # space & ASCII punctuation
        else:
            cls.append('en')               # — – “ ” × ➔ ├ ─ └ ... : keep in Times New Roman
    # 2) neutral takes the class of the char on its left (or right at line start)
    for i, c in enumerate(cls):
        if c == 'neutral':
            if i > 0:
                cls[i] = cls[i - 1]
            else:
                nxt = next((x for x in cls[i + 1:] if x != 'neutral'), 'en')
                cls[i] = nxt
    # a neutral that came after a non-ASCII 'en' symbol should still follow it – fine.
    runs = []
    for idx, (ch, c) in enumerate(zip(line, cls)):
        if runs and runs[-1][1] == c:
            runs[-1][0] += ch
        else:
            runs.append([ch, c, idx])
    result = []
    for text, c, start in runs:
        if c == 'bn':
            result.append((convert_bn(text, line[start - 1] if start > 0 else ''), 'bn'))
        else:
            result.append((text, 'en'))
    return result


EQ_FRAC = re.compile(r'\{\s*EQ\s*\\f\(\s*([^,()]*?)\s*,\s*([^()]*?)\s*\)\s*\}')


def line_to_items(line: str):
    """Like split_runs, but turns Word field codes  { EQ \\f(a,b) }  into ('frac', (num_runs, den_runs))."""
    items = []
    pos = 0
    for m in EQ_FRAC.finditer(line):
        if m.start() > pos:
            items += split_runs(line[pos:m.start()])
        num = split_runs(m.group(1))
        den = split_runs(m.group(2))
        items.append(((num, den), 'frac'))
        pos = m.end()
    if pos < len(line):
        items += split_runs(line[pos:])
    return items


# =============================================================================
#  txt  ->  Word (.docx)       usage:  python txt_to_bijoy_docx.py input.txt [output.docx]
#  needs:  pip install python-docx
# =============================================================================
M_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'


def _omml_fraction(num_runs, den_runs, bn_pt, en_pt):
    """Build an inline Word equation  <m:oMath><m:f>..</m:f></m:oMath>."""
    from lxml import etree

    def M(tag):
        return '{%s}%s' % (M_NS, tag)

    def W(tag):
        return '{%s}%s' % (W_NS, tag)

    def make_runs(parent, runs):
        for text, kind in runs:
            if not text:
                continue
            font, size = ('SutonnyMJ', bn_pt) if kind == 'bn' else ('Times New Roman', en_pt)
            r = etree.SubElement(parent, M('r'))
            mrpr = etree.SubElement(r, M('rPr'))
            etree.SubElement(mrpr, M('nor'))                  # normal text -> keeps our font
            wrpr = etree.SubElement(r, W('rPr'))
            rf = etree.SubElement(wrpr, W('rFonts'))
            for a in ('ascii', 'hAnsi', 'cs', 'eastAsia'):
                rf.set(W(a), font)
            sz = etree.SubElement(wrpr, W('sz')); sz.set(W('val'), str(int(size * 2)))
            szcs = etree.SubElement(wrpr, W('szCs')); szcs.set(W('val'), str(int(size * 2)))
            t = etree.SubElement(r, M('t'))
            t.text = text
            t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')

    omath = etree.Element(M('oMath'))
    f = etree.SubElement(omath, M('f'))
    num = etree.SubElement(f, M('num')); make_runs(num, num_runs)
    den = etree.SubElement(f, M('den')); make_runs(den, den_runs)
    return omath


def build_docx(lines_runs, out_path, bn_pt=14, en_pt=12):
    from docx import Document
    from docx.shared import Pt, Mm
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    d = Document()
    z = d.settings.element.find(qn('w:zoom'))          # python-docx template quirk
    if z is not None and z.get(qn('w:percent')) is None:
        z.set(qn('w:percent'), '100')
    sec = d.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)          # A4
    sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Mm(20)

    st = d.styles['Normal']
    st.font.name = 'Times New Roman'
    st.font.size = Pt(en_pt)
    st.paragraph_format.space_after = Pt(0)
    st.paragraph_format.line_spacing = 1.15

    def set_font(run, name, size):
        run.font.size = Pt(size)
        rpr = run._r.get_or_add_rPr()
        rf = rpr.find(qn('w:rFonts'))
        if rf is None:
            rf = OxmlElement('w:rFonts'); rpr.insert(0, rf)
        for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
            rf.set(qn(a), name)

    for runs in lines_runs:
        p = d.add_paragraph()
        for text, kind in runs:
            if kind == 'frac':                       # { EQ \f(লব,হর) }  ->  আসল Word ভগ্নাংশ
                p._p.append(_omml_fraction(text[0], text[1], bn_pt, en_pt))
                continue
            r = p.add_run(text)
            if kind == 'bn':
                set_font(r, 'SutonnyMJ', bn_pt)
                r._r.get_or_add_rPr().append(OxmlElement('w:noProof'))   # no red squiggles
            else:
                set_font(r, 'Times New Roman', en_pt)
    d.save(out_path)


def convert_file(in_path, out_path=None):
    with open(in_path, encoding='utf-8-sig') as f:
        text = f.read()
    text = text.replace('\r\n', '\n').replace('\r', '\n')            # Windows line endings
    text = text.replace('\u0644\u0627', '\u09b2\u09be')       # stray Arabic لا -> লা
    lines_runs = [line_to_items(line) for line in text.split('\n')]
    out_path = out_path or in_path.rsplit('.', 1)[0] + '_bijoy.docx'
    build_docx(lines_runs, out_path)
    print('Saved:', out_path)
    if fallback_log:
        print('\nএই যুক্তবর্ণগুলোর গ্লিফ টেবিলে নেই, হসন্ত (&) দিয়ে বসানো হয়েছে:')
        for k, v in fallback_log.items():
            print('  ', k, '->', v)
        print("FULL টেবিলে যোগ করে দিলে ঠিক হয়ে যাবে।")


if __name__ == '__main__':
    import sys
    if len(sys.argv) < 2:
        print('usage: python txt_to_bijoy_docx.py input.txt [output.docx]')
    else:
        convert_file(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
