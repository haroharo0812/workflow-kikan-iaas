# -*- coding: utf-8 -*-
import re, os

SRC = 'C:/Users/HideoA/Downloads/'
OUT = 'C:/Users/HideoA/Desktop/Calude/workflow-kikan-iaas/ワークフロー型基幹システム 統合設計書.html'

app  = open(SRC+'設計書.html', encoding='utf-8').read()
iaas = open(SRC+'IaaS設計書.html', encoding='utf-8').read()
fig  = open(SRC+'インフラ構成図.html', encoding='utf-8').read()

# ---------- 1. 元設計書：CSS と本文 ----------
base_css = re.search(r'<style>(.*?)</style>', app, re.S).group(1)
app_nav  = re.search(r'<nav>(.*?)</nav>', app, re.S).group(1)
app_nav_links = re.findall(r'<a href="#s\d+">[^<]*</a>', app_nav)
main_in = app[app.index('<main>')+6: app.rindex('</main>')]
main_in = re.sub(r'<header class="doc">.*?</header>', '', main_in, flags=re.S)
main_in = re.sub(r'<footer>.*?</footer>', '', main_in, flags=re.S)
part1 = main_in.strip()

# ---------- 2. 構成図：図の抽出 ----------
figs = {}
for m in re.finditer(r'<section>\s*<h2>図(\d)\.\s*(.*?)</h2>(.*?)</section>', fig, re.S):
    n = int(m.group(1))
    raw = m.group(2)
    sub = re.search(r'<span>(.*?)</span>', raw)
    title = re.sub(r'<span>.*?</span>', '', raw, flags=re.S).strip()
    body  = m.group(3).strip()
    figs[n] = (title, sub.group(1).strip() if sub else '', body)
assert len(figs) == 5, sorted(figs.keys())

t, s_, b = figs[1]
b = re.sub(r'<div class="note"><strong>この構成にした理由</strong>.*?</div>\s*$', '', b, flags=re.S)
figs[1] = (t, s_, b)

def figblock(n):
    title, sub, body = figs[n]
    cap = '<h4 class="figcap">図%d.　%s<span>%s</span></h4>' % (n, title, sub)
    return cap + '\n' + body

# ---------- 3. IaaS 設計書：章の抽出 ----------
secs = {}
for m in re.finditer(r'<section id="s(\d+)">(.*?)</section>', iaas, re.S):
    secs[int(m.group(1))] = m.group(2).strip()
assert sorted(secs.keys()) == list(range(1, 21)), sorted(secs.keys())

OFFSET = 39
TITLE_OVERRIDE = {
    1:  'インフラ設計の目的と前提',
    7:  'データベース基盤設計',
    11: 'セキュリティ基盤設計',
}
FIG_AT = {5: 1, 12: 2, 10: 3, 9: 4, 2: 5}

def convert(n, html):
    new_n = n + OFFSET
    def h2(m):
        t = re.sub(r'^\d+\.\s*', '', m.group(1))
        t = TITLE_OVERRIDE.get(n, t)
        return '<h2 id="s%d">%d. %s</h2>' % (new_n, new_n, t)
    html = re.sub(r'<h2>(.*?)</h2>', h2, html, flags=re.S)
    html = re.sub(r'<h3>%d-(\d+)\.' % n,
                  lambda m: '<h3>%d-%s.' % (new_n, m.group(1)), html)
    return html

body2 = []
for n in range(1, 21):
    h = convert(n, secs[n])
    if n in FIG_AT:
        fb = figblock(FIG_AT[n])
        if n == 2:
            h = h + '\n' + fb
        elif n == 9:
            h = h + '\n' + fb
        elif n == 5:
            h = h.replace('</p>', '</p>\n' + fb, 1)
        elif n == 10:
            h = h.replace('</ol>', '</ol>\n' + fb, 1)
        elif n == 12:
            h = h.replace('</p>', '</p>\n' + fb, 1)
    body2.append(h)
part2 = '\n\n<!-- ============================================================ -->\n\n'.join(body2)

# ---------- 4. 注記クラスの読み替え ----------
part2 = part2.replace('class="note blue"', 'class="__NB__"')
part2 = part2.replace('class="note red"',  'class="__CR__"')
part2 = part2.replace('class="note green"','class="__OK__"')
part2 = part2.replace('class="note"',      'class="warn"')
part2 = part2.replace('class="__NB__"', 'class="note"')
part2 = part2.replace('class="__CR__"', 'class="crit"')
part2 = part2.replace('class="__OK__"', 'class="ok"')
part2 = part2.replace('class="n"', 'class="num"')

# ---------- 5. 文言・参照の統合 ----------
reps = [
 ('18-4 に記載', '57-4 に記載'),
 ('16 章の改修', '55 章の改修'),
 ('14 章の運用作業へ移行', '53 章の運用作業へ移行'),
 ('構成の全体像は別紙「インフラ構成図」の図1を参照してください。ここでは構成要素の一覧を示します。',
  '構成の全体像は下の図1のとおりです。あわせて構成要素の一覧を示します。'),
 ('個別の許可経路は別紙「インフラ構成図」の図4を参照してください。',
  '個別の許可経路は下の図4のとおりです。'),
 ('別紙「インフラ構成図」の図3を参照してください。', '下の図3のとおりです。'),
 ('詳細は別紙「インフラ構成図」の図2を参照してください。ここでは各段の仕様を表にします。',
  '全体像は下の図2のとおりです。ここでは各段の仕様を表にします。'),
 ('別紙「インフラ構成図」の図2', '図2'),
 ('別紙「インフラ構成図」の図5', '図5'),
 ('別紙「インフラ構成図」の図1', '図1'),
 ('別紙「インフラ構成図」の図4', '図4'),
 ('設計書（全39章）', '第I部（1〜39章）'),
 ('現行の設計書 20 章では', '第I部 20 章では'),
]
for a, b in reps:
    part2 = part2.replace(a, b)
part2 = re.sub(r'設計書\s*(\d+)-(\d+)', r'第I部 \1-\2', part2)
part2 = re.sub(r'設計書\s*(\d+)\s*章', r'第I部 \1 章', part2)
part2 = re.sub(r'設計書(\d+)章', r'第I部 \1 章', part2)
part2 = part2.replace('本書', '第II部')
part2 = part2.replace('基準（第II部の構成）', '基準（本設計の構成）')
part2 = part2.replace('第II部のスコープ', '第 II 部のスコープ')

# ---------- 6. 目次 ----------
p2_titles = re.findall(r'<h2 id="s(\d+)">(\d+)\.\s*(.*?)</h2>', part2)
nav_lines = ['<h2>第 I 部　業務・アプリケーション設計</h2>']
nav_lines += ['  ' + a for a in app_nav_links]
nav_lines.append('<h2 class="navpart">第 II 部　インフラ・運用設計</h2>')
for sid, num, t in p2_titles:
    nav_lines.append('  <a href="#s%s">%s. %s</a>' % (sid, num, re.sub(r'<[^>]+>', '', t)))
nav = '\n'.join(nav_lines)

extra_css = """
/* ===== 統合設計書 追加スタイル（第II部・図版） ===== */
nav h2.navpart{margin-top:22px; padding-top:14px; border-top:1px solid var(--border)}
.partcover{
  margin:56px 0 8px; padding:26px 30px; border-radius:6px; color:#fff;
  background:linear-gradient(135deg,var(--primary-dark),var(--primary));
}
.partcover .pno{font-size:12.5px; letter-spacing:.22em; opacity:.85}
.partcover h2{margin:6px 0 8px; padding:0; border:0; background:none; color:#fff; font-size:24px}
.partcover p{margin:0; font-size:13.5px; opacity:.93; line-height:1.75}
.crit{
  border-left:4px solid var(--danger); background:#fdecec;
  padding:12px 16px; margin:14px 0; border-radius:0 4px 4px 0; font-size:14px;
}
.crit b, .crit strong{color:var(--danger)}
.lead{color:var(--sub); font-size:14px; margin:10px 0 14px}
.small{font-size:12.5px; color:var(--sub)}
h4.figcap{
  margin:26px 0 8px; padding:6px 0 6px 12px; font-size:15px; color:var(--primary-dark);
  border-left:4px solid var(--accent);
}
h4.figcap span{font-size:12.5px; color:var(--sub); font-weight:400; margin-left:10px}
.figwrap{
  overflow-x:auto; border:1px solid var(--border); border-radius:5px;
  background:#fbfcfd; padding:12px; margin:10px 0 6px;
}
.figwrap svg{display:block}
.figwrap svg text{font-family:"Yu Gothic UI","Yu Gothic","Hiragino Sans","Noto Sans JP",sans-serif}
.figwrap .t{font-size:13px; fill:#20262e}
.figwrap .ts{font-size:11.5px; fill:#68707a}
.figwrap .tb{font-size:14px; font-weight:600; fill:#20262e}
.figwrap .tz{font-size:12.5px; font-weight:700; letter-spacing:.04em}
.legend{display:flex; flex-wrap:wrap; gap:16px; margin:10px 0 4px; font-size:12.5px; color:var(--sub)}
.legend i{display:inline-block; width:14px; height:14px; border-radius:3px; margin-right:6px; vertical-align:-2px}
.kpi{display:flex; flex-wrap:wrap; gap:12px; margin:18px 0}
.kpi div{flex:1 1 180px; background:var(--surface); border:1px solid var(--border); border-radius:5px; padding:14px 16px}
.kpi b{display:block; font-size:23px; color:var(--primary-dark); font-family:Consolas,monospace}
.kpi span{font-size:12.5px; color:var(--sub)}
tr.grp td{background:#dfe9f3; font-weight:700; color:var(--primary-dark)}
tr.tot td{background:var(--primary-dark); color:#fff; font-weight:700}
tr.sub td{background:var(--primary-light); font-weight:600}
td.nt{background:#fafbfc; color:var(--sub); font-size:12.5px}
td.num,th.num{text-align:right; font-family:Consolas,monospace; white-space:nowrap}
@media print{
  nav{display:none}
  main{max-width:none; padding:0}
  .partcover{break-before:page}
  h2{break-after:avoid}
  table,.figwrap{break-inside:avoid}
}
"""

cover1 = """
<div class="partcover" id="part1">
  <div class="pno">P A R T &nbsp;I</div>
  <h2>業務・アプリケーション設計</h2>
  <p>現行システム（ローカル環境で動作する WinForms + SQL Server 構成）の機能・データ構造・業務ロジックの設計です（1〜39章）。<br>
  第 II 部のインフラ設計は、この内容を前提として組み立てています。</p>
</div>
"""

cover2 = """
<div class="partcover" id="part2">
  <div class="pno">P A R T &nbsp;II</div>
  <h2>インフラ・運用設計（約3,000名規模 ／ Microsoft Azure IaaS）</h2>
  <p>第 I 部のシステムを、従業員約3,000名の企業の本番システムとして構築する場合の
  IaaS 構成・デプロイメント方式・セキュリティ・多段階バックアップ・年間費用の設計です（40〜59章）。<br>
  Microsoft Entra ID による SSO を必須要件とし、ランサムウェア対策を前提としています。図1〜図5 を本文中に収めています。</p>
</div>
"""

html = """<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ワークフロー型基幹システム 統合設計書（業務設計＋Azure IaaS インフラ設計）</title>
<style>
%s
%s
</style>
</head>
<body>
<div id="layout">
<nav>
%s
</nav>

<main>
<header class="doc">
  <h1>ワークフロー型基幹システム 統合設計書</h1>
  <div class="meta">
    第 I 部　業務・アプリケーション設計（C# WinForms + Microsoft SQL Server）　／
    第 II 部　インフラ・運用設計（約3,000名規模・Microsoft Azure IaaS）<br>
    2026年9月　｜　全59章＋図5点　｜　費用は Azure 小売価格 API（JPY 建て・Japan East・2026年9月時点）に基づく想定値
  </div>
</header>
%s
%s

%s
%s

<footer>
ワークフロー型基幹システム 統合設計書 ／ 第 I 部：C# (WinForms) + Microsoft SQL Server ／ 第 II 部：Microsoft Azure IaaS（約3,000名規模）<br>
第 II 部の金額は Azure 小売価格 API（JPY 建て・Japan East・2026年9月時点）に基づく想定値であり、実際の請求額を保証するものではありません。未確認事項は 59 章に一覧しています。
</footer>
</main>
</div>
</body>
</html>
""" % (base_css, extra_css, nav, cover1, part1, cover2, part2)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(html)
print('written', len(html))
print('part2 chapters:', len(p2_titles))
