import re, sys

def cjk(s):
    return len(re.findall(r'[\u4e00-\u9fff]', s))

path = sys.argv[1]
t = open(path, encoding='utf-8').read()
total = cjk(t)
print('全文件汉字:', total)

# split regions
def region(t, start_pat, end_pat=None):
    m = re.search(start_pat, t)
    if not m:
        return None
    s = m.start()
    if end_pat:
        m2 = re.search(end_pat, t[m.end():])
        e = m.end() + m2.start() if m2 else len(t)
    else:
        e = len(t)
    return t[s:e]

body_start = t.find('## 一　引言')
body_end_marker = re.search(r'## 注释', t)
body = t[body_start: body_end_marker.start()] if body_end_marker else t[body_start:]
print('正文（一～七节，含两表）:', cjk(body))

# tables
tabs = re.findall(r'\*\*表 [12].*?(?=\n## |\n### |\n##|\Z)', body, re.S)
for i, tb in enumerate(tabs, 1):
    print('  表%d 汉字:' % i, cjk(tb))
tbl_total = sum(cjk(x) for x in tabs)
print('正文不含表:', cjk(body) - tbl_total)

ab = region(t, r'\*\*摘要\*\*', r'\*\*关键词\*\*')
print('摘要汉字:', cjk(ab) if ab else 'NA')
kw = region(t, r'\*\*关键词\*\*', r'## 一')
print('关键词行汉字:', cjk(kw) if kw else 'NA')
for name in ['注释', '参考文献', '作者按']:
    r = region(t, r'## ' + name)
    print(name, '汉字:', cjk(r) if r else 'NA')
