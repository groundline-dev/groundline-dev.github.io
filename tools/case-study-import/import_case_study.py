#!/usr/bin/env python3
"""Import the case study .docx into index.html.

    python3 -I tools/case-study-import/import_case_study.py "<path to Case Study.docx>"

See README.md in this folder for the whole workflow.

What it does
  * Converts the Word document to plain HTML: h2/h3 (numbered, so the sidebar
    outline reads "1. Introduction", "1.1 …"), h4/h5 (all headings get ids),
    paragraphs, lists, tables, footnotes (as numbered notes at the end) and links.
  * Places diagrams from tags in the doc. A paragraph that is only a tag:
        [DIAGRAM: Our-omission-steps]                board, with the board's caption
        [DIAGRAM: Our-omission-steps | Caption text]  the doc's caption instead
        [DIAGRAM: Decisions-tier-table | wide]        breaks out of the text column
        [DIAGRAM: TODO what it should show]           a dashed placeholder
    The name is the artifact board's name (boards/<name>-light.dc.html). Images
    in the doc are never used. Diagrams are rewritten to use the site's tokens,
    the play-once animation in js/diagrams.js, and unique ids.
  * Until the doc has its first tag, the legacy rules below (IMAGES, REPLACE,
    AFTER, WIDE) place the diagrams instead. Once it has one, they are ignored.
  * Draft leftovers (word counts, [TODO …], [LINK …], the Todo list) are kept
    and marked class="draft-note" so they are easy to spot and to strip later.
  * Replaces everything between <!-- BEGIN CASE STUDY --> and
    <!-- END CASE STUDY --> in index.html. Run it again for each new draft.
  * Writes the diagram styles into the generated block of css/diagrams.css.
  * Writes a report to out/last-import.md (not tracked): each figure, what
    changed since the last run, unused boards, warnings, and repo hooks
    (HOOKS) whose heading has gone.
"""
import html, re, sys, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
CANVAS = HERE / 'boards'
OUT = HERE / 'out'

# ---------------------------------------------------------------- config ----
PH = 'placeholder:'          # a placeholder figure, followed by what it will show
# a paragraph that is only "[DIAGRAM: name | option | option]"
TAG = re.compile(r'^\[\s*DIAGRAM\s*:\s*([^\]|]+?)\s*((?:\|[^\]]*)?)\]\s*$', re.I)
# doc tables left out of the site because boards show the same numbers
# (the first cell of the table starts with this text); delete a line to keep that table
DROP_TABLES = {'Evaluator': 'Existing-omissions, Existing-commissions and Existing-tradeoff show the same numbers'}
# repo-only visuals and the heading ids they hook onto; the report warns if one is gone
HOOKS = {'js/pipeline.js (step strip and fact card)': ['extract', 'rank', 'check', 'refute', 'score-and-flag'],
         'index.html landing page (its "See how it works" links)': ['our-solution-groundline', 'solution-design',
                                                                   'return-information-that-is-useful-to', 'integrations-architecture']}

# --- legacy placement, used only while the doc has no [DIAGRAM: …] tags ---
# doc image (word/media/<name>) -> figures that replace it
IMAGES = {
    'image1':  ['Integrations-library'],
    'image2':  ['Integrations-deepeval'],
    'image3':  ['Decisions-adapter-swap'],
    'image4':  ['Our-commission-lanes'],
    'image5':  ['Our-omission-results', 'Our-commission-results', 'Our-tradeoff'],
    'image6':  ['Integrations-self-hosted'],
    'image7':  [PH + 'Observability: your model client sends each call through your LLM gateway and records it in your monitoring'],
    'image8':  [PH + "Our omissions pipeline beside Composo's research pipeline (B3), step by step"],
    'image9':  ['Decisions-aws-up'],
    'image10': ['Decisions-caddy-ec2'],
    'image11': ['Decisions-rps-pifcr'],
    'image12': ['Decisions-phone-line'],
    'image13': ['Decisions-tier-table'],
}
# a paragraph that starts with this text is replaced by these figures
REPLACE = {
    '[ DIAGRAM: Omissions Evaluator': ['Our-omission-steps'],
    '[DIAGRAM: where Groundline runs': ['Our-integration-table'],
    # the doc's wide comparison table -> the canvas tables with the same numbers
    # (delete this line to keep the doc's own table instead)
    'TABLE:Evaluator': ['Existing-omissions', 'Existing-commissions', 'Existing-tradeoff'],
}
# captions for boards that have none on the canvas (the board's title on the canvas)
CAPTIONS = {
    'Problem-variants': 'Enumerate-then-check variants.',
    'Existing-overview': 'Options overview.',
    'Existing-omissions': 'Omission results.',
    'Existing-commissions': 'Commission results.',
    'Our-omission-results': 'Omission results with Groundline.',
    'Our-commission-results': 'Commission results with Groundline.',
    'Our-result-card': 'Example result.',
    'Our-integration-table': 'Ways to use Groundline.',
    'Decisions-adapter-swap': 'Supporting a new eval tool swaps only the eval-tool side of the adapter.',
}
# figures inserted after the paragraph (or table) that starts with this text
AFTER = {
    'Commissions, often called hallucinations, are relatively simple to spot': ['Intro-example'],
    'Commissions, it turns out, are relatively simple errors': ['Problem-scores'],
    'The enumerate-then-check pattern is used across': ['Problem-variants'],
    'We compare Composo’s and DeepEval’s evaluators': ['Existing-overview'],
    'Unlike DeepEval’s SummarizationMetric and HallucinationMetric': ['Our-result-card'],
}
WIDE = {'Decisions-adapter-swap', 'Decisions-tier-table', 'TABLE:Evaluator'}  # break out of the text column

# ------------------------------------------------------------- docx read ----
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
esc = lambda s: html.escape(s, quote=False)
warn = []


class Doc:
    def __init__(self, path):
        z = zipfile.ZipFile(path)
        x = lambda n: ET.fromstring(z.read(n))
        self.rels = {r.get('Id'): r.get('Target') for r in x('word/_rels/document.xml.rels')}
        self.body = x('word/document.xml').find(W + 'body')
        self.notes = {f.get(W + 'id'): f for f in x('word/footnotes.xml').findall(W + 'footnote')}
        num = x('word/numbering.xml')
        absf = {a.get(W + 'abstractNumId'): {l.get(W + 'ilvl'): l.find(W + 'numFmt').get(W + 'val')
                for l in a.findall(W + 'lvl') if l.find(W + 'numFmt') is not None}
                for a in num.findall(W + 'abstractNum')}
        self.numfmt = {n.get(W + 'numId'): absf.get(n.find(W + 'abstractNumId').get(W + 'val'), {})
                       for n in num.findall(W + 'num')}
        self.fn_order = []      # footnote ids in order of first reference

    # inline content of a paragraph -> (html, plain text, [image names])
    def inline(self, p):
        out, plain, imgs = [], [], []

        def runs(el, href=None):
            for c in el:
                if c.tag == W + 'hyperlink':
                    rid = c.get(R + 'id')
                    runs(c, self.rels.get(rid) if rid else None)
                elif c.tag == W + 'r':
                    run(c, href)
                elif c.tag in (W + 'ins', W + 'smartTag', W + 'sdt', W + 'sdtContent'):
                    runs(c, href)

        def run(r, href):
            rp = r.find(W + 'rPr')
            on = lambda t: rp is not None and rp.find(W + t) is not None and rp.find(W + t).get(W + 'val') not in ('0', 'false')
            font = (rp.find(W + 'rFonts').get(W + 'ascii') or '') if rp is not None and rp.find(W + 'rFonts') is not None else ''
            mono = any(k in font for k in ('Mono', 'Courier', 'Consolas', 'Menlo'))
            buf = []
            for c in r:
                if c.tag == W + 't':
                    buf.append(esc(c.text or '')); plain.append(c.text or '')
                elif c.tag == W + 'tab':
                    buf.append(' '); plain.append(' ')
                elif c.tag == W + 'br':
                    buf.append('<br>')
                elif c.tag == W + 'footnoteReference':
                    fid = c.get(W + 'id')
                    if fid not in self.fn_order: self.fn_order.append(fid)
                    n = self.fn_order.index(fid) + 1
                    buf.append(f'<sup class="fn"><a href="#fn-{n}" id="fnref-{n}-{len(out)}">{n}</a></sup>')
                elif c.tag in (W + 'drawing', W + 'pict', '{urn:schemas-microsoft-com:vml}shape'):
                    for b in c.iter(A + 'blip'):
                        imgs.append(Path(self.rels.get(b.get(R + 'embed'), '')).stem)
            s = ''.join(buf)
            if not s: return
            if mono: s = f'<code>{s}</code>'
            if on('b'): s = f'<strong>{s}</strong>'
            if on('i'): s = f'<em>{s}</em>'
            if href: s = f'<a href="{html.escape(href)}">{s}</a>'
            out.append(s)

        runs(p)
        h = re.sub(r'</strong><strong>|</em><em>|</code><code>', '', ''.join(out))
        return h.strip(), ''.join(plain).replace('\u200b', '').strip(), imgs

    def style(self, p):
        s = p.find(f'{W}pPr/{W}pStyle')
        return s.get(W + 'val') if s is not None else ''

    def numinfo(self, p):
        n = p.find(f'{W}pPr/{W}numPr')
        if n is None or n.find(W + 'numId') is None: return None
        nid = n.find(W + 'numId').get(W + 'val')
        il = n.find(W + 'ilvl'); il = il.get(W + 'val') if il is not None else '0'
        return int(il), ('ol' if self.numfmt.get(nid, {}).get(il) == 'decimal' else 'ul')


def all_bold(p):
    rs = [r for r in p.iter(W + 'r') if ''.join(t.text or '' for t in r.iter(W + 't')).strip()]
    return bool(rs) and all(r.find(f'{W}rPr/{W}b') is not None and r.find(f'{W}rPr/{W}b').get(W + 'val') not in ('0', 'false') for r in rs)


def draftify(h):
    """Mark bracketed draft notes inline: [TODO …], [LINK TO …]."""
    return re.sub(r'\[(?!\s*DIAGRAM)[^\[\]<]{2,}\]', lambda m: f'<span class="draft-note">{m.group(0)}</span>', h)


def slug(t, used):
    s = '-'.join(re.sub(r'[^a-z0-9]+', ' ', t.lower()).split()[:6]) or 'section'
    base, i = s, 2
    while s in used: s, i = f'{base}-{i}', i + 1
    used.add(s); return s

# ------------------------------------------------------------- figures ------


def parse_tokens():
    """Light and dark values of every token in css/tokens.css."""
    t = (ROOT / 'css/tokens.css').read_text()
    t = re.sub(r'/\*.*?\*/', '', t, flags=re.S)
    light = dict(re.findall(r'(--[\w-]+)\s*:\s*([^;]+);', t[:t.index('@media')]))
    dm = re.search(r':root\[data-theme=dark\]\{(.*?)\}', t, re.S)
    dark = dict(light, **dict(re.findall(r'(--[\w-]+)\s*:\s*([^;]+);', dm.group(1))))
    norm = lambda v: v.strip().lower()
    return {k: (norm(v), norm(dark[k])) for k, v in light.items()}


TOK = parse_tokens()
TOKENS = set(TOK)
DARK = {}   # figure name -> {var: dark value}, from boards/dark-wrappers.json
_dw = CANVAS / 'dark-wrappers.json'
if _dw.exists():
    import json
    DARK = {k: dict((a.strip(), b.strip()) for a, b in re.findall(r'(--[\w-]+):([^;]+)', v))
            for k, v in json.loads(_dw.read_text()).items()}
DARK_SEL = (':root[data-theme=dark] {s}', '@media (prefers-color-scheme:dark){{:root:not([data-theme=light]) {s}{{{d}}}}}')


class Figures:
    def __init__(self):
        self.n = 0
        self.rules = {}          # selector -> {figure name: {prop: value}}
        self.vars = []           # (selector, light decls, dark decls) per figure
        self.keyframes = []      # board animations, renamed per figure
        self.animated = set()    # boards with their own animation rules
        self.used = []
        self.records = []        # one per figure, for the report
        self.section = ''        # the h2/h3 the next figure sits under
        self.dropped_tables = []

    def make(self, name, wide=None, caption=None, source='legacy'):
        self.n += 1
        n = self.n
        wide = ' wide' if (name in WIDE if wide is None else wide) else ''
        if name.startswith(PH):
            what = name[len(PH):]
            self.used.append(f'Figure {n}: placeholder ({what})')
            self.records.append({'n': n, 'board': None, 'what': what, 'section': self.section, 'source': source})
            return (f'<figure class="fig ph-fig{wide}">\n <div class="box"><span>Diagram to come</span></div>\n'
                    f' <figcaption>Figure {n} (placeholder): {esc(what)}</figcaption>\n</figure>')
        f = CANVAS / f'{name}-light.dc.html'
        if not f.exists():
            warn.append(f'no board file boards/{f.name}: add "{name}" from the artifact, or check the tag\'s spelling; used a placeholder')
            self.n -= 1
            return self.make(PH + name, wide=bool(wide), source=source)
        src = f.read_text()
        # the board's wrapper div (first div after the <helmet>), which sets its light colour values
        body = src[src.index('</helmet>'):] if '</helmet>' in src else src
        m = re.search(r'<div class="([\w-]+)" style="([^"]*)">(.*)</div>\s*</x-dc>', body, re.S)
        if not m:
            warn.append(f'{name}: no wrapper div found; used a placeholder')
            self.n -= 1
            return self.make(PH + name, wide=bool(wide), source=source)
        cls, wstyle, inner = m.group(1), m.group(2), m.group(3).strip()
        self.collect_rules(src, cls, name)
        self.map_vars(name, cls, dict((a.strip(), b.strip()) for a, b in re.findall(r'(--[\w-]+):([^;]+)', wstyle)))
        # the caption is the last top-level <div> after the drawing
        # (older boards style it inline; the Solution design boards use class="cap")
        cm = re.search(r'<div (?:style="font-size:14px;line-height:20px;color:var\(--muted\)"|class="cap")>((?:(?!<div).)*?)</div>\s*$', inner, re.S)
        board_caption, art = (cm.group(1).strip(), inner[:cm.start()].strip()) if cm else (CAPTIONS.get(name, ''), inner)
        fc = re.search(r'<figcaption[^>]*>(.*?)</figcaption>', art, re.S)
        if fc:                                   # a board that is itself a <figure> with a caption
            board_caption = board_caption or fc.group(1).strip()
            art = art[:fc.start()] + art[fc.end():]
        art = re.sub(r'<figure( class="([^"]*)")?', lambda m: '<div class="%s"' % ' '.join(c for c in (m.group(2) or '').split() if c != 'fig'), art)
        art = art.replace('</figure>', '</div>')
        if caption is None:
            caption = board_caption
        if not caption: warn.append(f'{name}: no caption found')
        if name not in DARK: warn.append(f'{name}: no dark colours in boards/dark-wrappers.json; dark mode may look wrong')
        art = self.uniq_ids(art, f'f{n}-')
        art = re.sub(r';?\s*animation:[^;"]*', '', art)            # looping canvas animation -> play once
        art = art.replace('style=";', 'style="').replace(' style=""', '')
        if art.lstrip().startswith('<svg'):      # only the board's own drawing, not an icon inside a table
            art = re.sub(r'<svg(?![^>]*class=)', '<svg class="dg-art"', art, count=1)
        if cls != 'dg':
            art = f'<div class="{cls}">\n{art}\n</div>'   # keeps the board's own scoped rules working
        self.used.append(f'Figure {n}: {name}')
        self.records.append({'n': n, 'board': name, 'what': re.sub(r'<[^>]+>', '', caption)[:80],
                             'section': self.section, 'source': source})
        moves = 'dg-a-' in art or name in self.animated     # only animated figures get a Replay button
        replay = (f'  <button class="dg-replay" type="button" hidden aria-label="Replay figure {n}">↻ Replay</button>\n'
                  if moves else '')
        return (f'<figure class="fig dg{wide}" data-dg data-src="{name}">\n <div class="dg-card">\n{art}\n </div>\n'
                f' <div class="dg-under">\n  <figcaption>Figure {n}: {caption}</figcaption>\n{replay}'
                f' </div>\n</figure>')

    def map_vars(self, name, cls, light):
        """Point each board colour variable at the site token with the same light and dark
        values, so the board follows the theme; otherwise use the board's own two values."""
        dark = DARK.get(name, {})
        sel = f'.dg[data-src="{name}"]' + ('' if cls == 'dg' else f' .{cls}')
        L, D = [], []
        for var, lv in light.items():
            if var in ('--font', '--mono', '--P'): continue
            dv = dark.get(var)
            if dv is None:
                if var not in TOK: warn.append(f'{name}: no dark value for {var} (light {lv}); it stays {lv} in dark mode')
                if var in TOK and TOK[var][0] == lv.lower(): continue
                L.append(f'{var}:{lv}'); continue
            key = (lv.lower(), dv.lower())
            match = [t for t, v in TOK.items() if v == key]
            if var in match: continue                       # same name, same values: nothing to do
            match = [t for t in match if t not in light]    # avoid var(--a) <-> var(--b) loops
            if match:
                L.append(f'{var}:var({match[0]})')
            else:
                L.append(f'{var}:{lv}'); D.append(f'{var}:{dv}')
        if L or D: self.vars.append((sel, L, D))

    @staticmethod
    def uniq_ids(s, pre):
        ids = set(re.findall(r'\bid="([^"]+)"', s))
        for i in sorted(ids, key=len, reverse=True):
            s = re.sub(rf'(\bid=")({re.escape(i)})(")', rf'\g<1>{pre}\2\3', s)
            s = re.sub(rf'#{re.escape(i)}(?=[)"\s])', f'#{pre}{i}', s)
            s = re.sub(rf'(aria-(?:labelledby|describedby)="[^"]*?)(?<![\w-]){re.escape(i)}(?![\w-])', rf'\g<1>{pre}{i}', s)
        return s

    PAGE_LEVEL = re.compile(r'^(\*|html|body|main|figure|figcaption|\.under|\.replay|\.reset|\.paused|\.fig)(?![\w-])')

    def collect_rules(self, src, cls, name):
        """Take the board's CSS: scope every rule under its wrapper, drop page-level rules,
        keep its own @keyframes (renamed per figure), and gate its animations behind .play
        so js/diagrams.js plays them once on scroll and Replay restarts them."""
        css = '\n'.join(re.findall(r'<style>(.*?)</style>', src, re.S))
        css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
        frames = dict(re.findall(r'@keyframes\s+([\w-]+)\s*\{((?:[^{}]*\{[^{}]*\})*[^{}]*)\}', css))
        css = re.sub(r'@keyframes[^{]+\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}', '', css)
        css = re.sub(r'@media[^{]+\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}', '', css)
        tag = re.sub(r'[^a-z0-9]+', '', name.lower())
        used_frames = set()
        for sel, decl in re.findall(r'([^{}]+)\{([^{}]*)\}', css):
            props = [x.strip().split(':', 1) for x in decl.split(';') if ':' in x]
            props = [(k.strip(), v.strip()) for k, v in props if not k.strip().startswith('--')]
            anim = any(k.startswith('animation') for k, _ in props)
            if anim:   # a looping canvas animation set on the wrapper's .dg-a-* classes: js/diagrams.js does these
                if cls in ('dg', 'gl-fig') or 'dg-a-' in sel: continue
            for one in sel.split(','):
                one = ' '.join(one.split())
                if not one or 'dg-a-' in one or self.PAGE_LEVEL.match(one): continue
                if cls != 'dg' and not one.startswith('.' + cls):
                    one = f'.{cls} {one}'
                if cls != 'dg': one = '.dg ' + one
                if anim:
                    one = one.replace('.dg ', '.dg .play ', 1); self.animated.add(name)
                cur = self.rules.setdefault(one, {}).setdefault(name, {})
                for k, v in props:
                    if k.startswith('animation'):
                        for fr in frames:
                            if re.search(rf'(?<![\w-]){re.escape(fr)}(?![\w-])', v):
                                v = re.sub(rf'(?<![\w-]){re.escape(fr)}(?![\w-])', f'{fr}-{tag}', v); used_frames.add(fr)
                    cur[k] = v                                # later declarations win, as in CSS
                if not cur: del self.rules[one][name]
        for fr in sorted(used_frames):            # sorted, so re-imports give the same file
            self.keyframes.append(f'@keyframes {fr}-{tag}{{{" ".join(frames[fr].split())}}}')

    def css(self, have):
        """Shared rules where every board agrees; per-figure rules where they differ."""
        out = []
        for sel, by in self.rules.items():
            if not by: continue
            props = {}
            for d in by.values():
                for k, v in d.items(): props.setdefault(k, set()).add(v)
            shared = {k: next(iter(v)) for k, v in props.items() if len(v) == 1 and all(k in d for d in by.values())}
            if shared and sel not in have:
                out.append(f'{sel}{{{";".join(f"{k}:{v}" for k, v in shared.items())}}}')
            for nm, d in by.items():
                own = {k: v for k, v in d.items() if k not in shared}
                if own and not (sel in have and not own):
                    psel = sel.replace('.dg ', f'.dg[data-src="{nm}"] ', 1)
                    out.append(f'{psel}{{{";".join(f"{k}:{v}" for k, v in own.items())}}}')
        out += self.keyframes
        for sel, L, D in self.vars:
            if L: out.append(f'{sel}{{{";".join(L)}}}')
            if D:
                d = ";".join(D)
                out.append(f':root[data-theme=dark] {sel}{{{d}}}')
                out.append(f'@media (prefers-color-scheme:dark){{:root:not([data-theme=light]) {sel}{{{d}}}}}')
        return out

# ---------------------------------------------------------------- build -----


def board_names():
    return {f.name[:-len('-light.dc.html')] for f in CANVAS.glob('*-light.dc.html')}


def read_tag(m):
    """(name, wide, caption) from a TAG match; caption None means the board's own."""
    name, wide, caption = m.group(1).strip(), False, None
    for opt in (o.strip() for o in m.group(2).split('|')[1:]):
        if opt.lower() == 'wide': wide = True
        elif opt: caption = esc(opt)
    return name, wide, caption


def is_todo(name):
    return re.match(r'(?i)todo\b', name) is not None


def build(doc):
    figs = Figures()
    out, used = [], set()
    boards = {b.lower(): b for b in board_names()}
    # tag mode: the doc has at least one tag naming a board (or a TODO)
    tags = [read_tag(m)[0] for p in doc.body.iter(W + 'p') if (m := TAG.match(doc.inline(p)[1].strip()))]
    tag_mode = any(n.lower() in boards or is_todo(n) for n in tags)
    doc.fn_order.clear()        # the scan above counted footnotes; count them again in order
    figs.mode = 'tags' if tag_mode else 'legacy'
    figs.ignored_images = 0
    h2n = h3n = 0
    lists = []                      # open list stack: [(tag, level)]
    in_bracket = False
    todo = None                     # collecting the Todo list into an aside
    skip_heading1 = False

    def close_lists(to=-1):
        while lists and lists[-1][1] > to:
            out.append(f'</li></{lists.pop()[0]}>')

    def emit_after(key):
        for k, names in AFTER.items():
            if key.startswith(k):
                for nm in names: out.append(figs.make(nm))
                AFTER_DONE.add(k)

    AFTER_DONE = set()

    def para(p):
        nonlocal h2n, h3n, in_bracket, todo, skip_heading1
        st = doc.style(p)
        h, t, imgs = doc.inline(p)
        if st.startswith('Heading') and st != 'Heading1' and len(t.split()) > 20:
            st = ''                     # body text that was styled as a heading by mistake
        if st == 'Heading1':
            close_lists()
            if todo is not None: out.append('</aside>'); todo = None
            if t.lower().startswith('todo'):
                out.append('<aside class="draft-note draft-block"><b>Todo (from the draft)</b>'); todo = True
            skip_heading1 = True
            return
        if not t and not imgs:
            return
        if st.startswith('Heading') and not t.strip() and (tag_mode or not imgs):
            figs.ignored_images += len(imgs)    # a heading with no words is never shown
            return
        if t in ('[', ']'):
            in_bracket = t == '['; return
        if t == 'Table of Contents':
            return
        m = TAG.match(t.strip())
        if tag_mode and m:
            close_lists()
            name, wide, caption = read_tag(m)
            if is_todo(name):
                what = re.sub(r'(?i)^todo\b[\s:—–-]*', '', name) or 'diagram to come'
                out.append(figs.make(PH + what, wide=wide, source='tag'))
            elif name.lower() in boards:
                out.append(figs.make(boards[name.lower()], wide=wide, caption=caption, source='tag'))
            else:
                warn.append(f'tag "[DIAGRAM: {name}]" names no board: fetch it from the artifact, or check the spelling; used a placeholder')
                out.append(figs.make(PH + name, wide=wide, source='tag'))
            figs.ignored_images += len(imgs)
            return
        if not tag_mode and t.startswith(tuple(REPLACE)):
            close_lists()
            for k, names in REPLACE.items():
                if t.startswith(k):
                    for nm in names: out.append(figs.make(nm))
                    AFTER_DONE.add(k)
            return
        if re.match(r'^\[?\s*DIAGRAM:', t):
            return
        li = doc.numinfo(p)
        h = draftify(h)
        if li and st not in ('Heading2', 'Heading3', 'Heading4', 'Heading5'):
            lvl, tag = li
            if lists and lists[-1][1] == lvl:
                out.append('</li><li>')
            elif lists and lists[-1][1] > lvl:
                close_lists(lvl); out.append('</li><li>')
            else:
                out.append(f'<{tag}><li>'); lists.append((tag, lvl))
            out.append(f'<span class="draft-note">{h}</span>' if in_bracket else h)
        else:
            close_lists()
            if st in ('Heading2', 'Heading3') and todo is not None:
                out.append('</aside>'); todo = None
            if st == 'Heading2':
                h2n += 1; h3n = 0
                out.append(f'\n<h2 id="{slug(t, used)}">{h2n}. {esc(t)}</h2>')
                figs.section = f'{h2n}. {t}'
            elif st == 'Heading3':
                h3n += 1
                out.append(f'\n<h3 id="{slug(t, used)}">{h2n}.{h3n} {esc(t)}</h3>')
                figs.section = f'{h2n}.{h3n} {t}'
            elif st == 'Heading4' or (all_bold(p) and len(t.split()) <= 12 and not imgs):
                out.append(f'<h4 id="{slug(t, used)}">{esc(t)}</h4>')
            elif st == 'Heading5':
                out.append(f'<h5 id="{slug(t, used)}">{esc(t)}</h5>')
            elif re.match(r'^\(~', t) or t.startswith('Moved:') or in_bracket:
                out.append(f'<p class="draft-note">{h}</p>')
            elif (len(t.split()) <= 7 and not re.search(r'[.:?!=,;]$', t) and not re.search(r'[=÷*]', t)
                  and not t.startswith(('[', '(', '*')) and not imgs):
                out.append(f'<h5 id="{slug(t, used)}">{h}</h5>')      # a bare label line in the doc, e.g. "Extract"
            elif t:
                out.append(f'<p>{h}</p>')
        for im in imgs:              # doc images are never shown; in legacy mode some stand for boards
            IMAGES_DONE.add(im)
            if tag_mode or im not in IMAGES:
                figs.ignored_images += 1
                continue
            close_lists()
            for nm in IMAGES[im]: out.append(figs.make(nm))
        if not li and not tag_mode:
            emit_after(t)

    IMAGES_DONE = set()

    def table(tb):
        close_lists()
        rows = tb.findall(W + 'tr')
        cells = lambda tr: [tc for tc in tr.findall(W + 'tc')]
        def cell(tc):
            parts = [draftify(doc.inline(p)[0]) for p in tc.iter(W + 'p')]
            return '<br>'.join(x for x in parts if x)
        first = ''.join(doc.inline(p)[1] for p in cells(rows[0])[0].iter(W + 'p')) if rows else ''
        key = 'TABLE:' + first.strip()
        drop = next((k for k in DROP_TABLES if first.strip().startswith(k)), None)
        if tag_mode and drop:
            figs.dropped_tables.append(f'table starting "{first.strip()[:40]}": {DROP_TABLES[drop]}')
            return
        if not tag_mode and key in REPLACE:
            for nm in REPLACE[key]: out.append(figs.make(nm))
            AFTER_DONE.add(key)
            return
        wide = ' wide' if key in WIDE else ''
        h = [f'<div class="tbl{wide}">\n<table>']
        if rows:
            h.append('<thead><tr>' + ''.join(f'<th>{cell(c)}</th>' for c in cells(rows[0])) + '</tr></thead>\n<tbody>')
            for tr in rows[1:]:
                h.append('<tr>' + ''.join(f'<td>{cell(c)}</td>' for c in cells(tr)) + '</tr>')
            h.append('</tbody>')
        h.append('</table>\n</div>')
        out.append('\n'.join(h))
        if not tag_mode: emit_after(key)

    def walk(parent):
        for el in parent:
            if el.tag == W + 'p':
                para(el)
            elif el.tag == W + 'tbl':
                table(el)
            elif el.tag == W + 'sdt':
                gal = el.find(f'.//{W}docPartGallery')
                if gal is not None and 'Contents' in (gal.get(W + 'val') or ''):
                    continue                    # the doc's own table of contents
                c = el.find(W + 'sdtContent')
                if c is not None: walk(c)

    walk(doc.body)
    close_lists()
    if todo is not None: out.append('</aside>')

    # References: footnotes as numbered notes
    if doc.fn_order:
        out.append('\n<h3 id="notes">Notes</h3>\n<ol class="fns">')
        for n, fid in enumerate(doc.fn_order, 1):
            h, _, _ = note_html(doc, doc.notes[fid])
            out.append(f'<li id="fn-{n}">{h}</li>')
        out.append('</ol>')

    if not tag_mode:
        for k in AFTER:
            if k not in AFTER_DONE: warn.append(f'AFTER anchor not found in the doc: "{k}"')
        for k in REPLACE:
            if k not in AFTER_DONE: warn.append(f'REPLACE anchor not found in the doc: "{k}"')
        for k in IMAGES:
            if k not in IMAGES_DONE: warn.append(f'doc image {k} is mapped but not in the doc')
    return '\n'.join(out), figs


def note_html(doc, f):
    parts = [doc.inline(p)[0] for p in f.iter(W + 'p')]
    h = ' '.join(x for x in parts if x)
    h = re.sub(r'<sup class="fn">.*?</sup>', '', h)    # the note's own number mark
    h = re.sub(r'(?<!href=")(https?://[^\s<]+[^\s<.,;)])', r'<a href="\1">\1</a>', h)
    return h.strip(), '', []


def main():
    if len(sys.argv) != 2: sys.exit(__doc__)
    doc = Doc(sys.argv[1])
    body, figs = build(doc)
    # tidy: empty <li> and list fragments
    body = re.sub(r'<li>\s*</li>', '', body)
    idx = ROOT / 'index.html'
    page = idx.read_text()
    a, b = '<!-- BEGIN CASE STUDY', '<!-- END CASE STUDY -->'
    if a not in page or b not in page: sys.exit(f'index.html needs {a} … --> and {b} inside #cs-content')
    start = page.index('-->', page.index(a)) + 3
    page = page[:start] + '\n' + body + '\n' + page[page.index(b):]
    idx.write_text(page)
    # styles: written into css/diagrams.css between generated markers,
    # skipping selectors the hand-written part of that file already defines
    dcss_p = ROOT / 'css/diagrams.css'
    dcss = dcss_p.read_text()
    ga, gb = '/* BEGIN GENERATED DIAGRAM STYLES', '/* END GENERATED DIAGRAM STYLES */'
    if ga not in dcss:
        dcss = dcss.rstrip() + f'\n\n{ga}: generated from the canvas diagrams.\n   Edits here are overwritten on the next import. */\n{gb}\n'
    hand = dcss[:dcss.index(ga)] + dcss[dcss.index(gb):]
    have = {' '.join(s.split()) for sel in re.findall(r'([^{}]+)\{', re.sub(r'/\*.*?\*/', '', hand, flags=re.S)) for s in sel.split(',')}
    gen = figs.css(have)
    head_end = dcss.index('*/', dcss.index(ga)) + 2
    dcss = dcss[:head_end] + '\n' + '\n'.join(gen) + '\n' + dcss[dcss.index(gb):]
    dcss_p.write_text(dcss)
    print(f'{len(gen)} generated diagram rules written to css/diagrams.css')
    print('\n'.join(figs.used))
    for w in warn: print('WARNING:', w)
    print('Report:', write_report(figs, body, sys.argv[1]).relative_to(ROOT))


def write_report(figs, body, src):
    """out/last-import.md (and .json, to compare with next time)."""
    import json, datetime
    OUT.mkdir(parents=True, exist_ok=True)
    jp, mp = OUT / 'last-import.json', OUT / 'last-import.md'
    before = json.loads(jp.read_text()) if jp.exists() else None
    now = {'figures': figs.records, 'mode': figs.mode}
    jp.write_text(json.dumps(now, indent=1, ensure_ascii=False))
    row = lambda r: f"| {r['n']} | {'`' + r['board'] + '`' if r['board'] else 'placeholder'} | {r['section']} | {r['what']} | {r['source']} |"
    L = [f'# Last import: {datetime.datetime.now():%Y-%m-%d %H:%M}', '',
         f'- Source: `{Path(src).name}`',
         f"- Placement: {'tags in the doc' if figs.mode == 'tags' else 'legacy rules (the doc has no [DIAGRAM: …] tags yet)'}",
         f'- Figures: {len(figs.records)}, of which placeholders: {sum(1 for r in figs.records if not r["board"])}',
         f'- Doc images ignored: {figs.ignored_images}', '']
    if before:
        old = {r['board']: r['section'] for r in before['figures'] if r['board']}
        new = {r['board']: r['section'] for r in figs.records if r['board']}
        ch = [f'- New: `{b}` in {new[b]}' for b in new if b not in old]
        ch += [f'- Removed: `{b}` (was in {old[b]})' for b in old if b not in new]
        ch += [f'- Moved: `{b}` from {old[b]} to {new[b]}' for b in new if b in old and old[b] != new[b]]
        if before.get('mode') != figs.mode: ch.insert(0, f"- Placement switched from {before.get('mode')} to {figs.mode}")
        L += ['## Changes since the last import', ''] + (ch or ['- None']) + ['']
    L += ['## Figures', '', '| # | Board | Section | Caption or note | Placed by |', '|---|---|---|---|---|']
    L += [row(r) for r in figs.records] + ['']
    unused = sorted(board_names() - {r['board'] for r in figs.records})
    L += ['## Boards not used', '', '(Only boards in boards/ are listed; the artifact may have more.)', '']
    L += [f'- `{b}`' for b in unused] or ['- None']
    L += ['']
    if figs.dropped_tables:
        L += ['## Doc tables left out', ''] + [f'- {t}' for t in figs.dropped_tables] + ['']
    ids = set(re.findall(r'\bid="([^"]+)"', body))
    hooks = [f'- {what}: heading `#{i}` is gone' for what, need in HOOKS.items() for i in need if i not in ids]
    L += ['## Repo hooks', ''] + (hooks or ['- All hooked headings are present']) + ['']
    L += ['## Warnings', ''] + ([f'- {w}' for w in warn] or ['- None']) + ['']
    mp.write_text('\n'.join(L))
    return mp


if __name__ == '__main__':
    main()
