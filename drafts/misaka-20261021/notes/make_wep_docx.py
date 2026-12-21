#!/usr/bin/env python3
"""把 markdown 转成《世界经济与政治》体例可用的 docx：
- pandoc 生成真正的 Word 页下注
- 脚注编号 ①②③（decimalEnclosedCircle）且每页重新编号
- 正文宋体五号、一级标题黑体四号、脚注宋体小五
用法: python3 notes/make_wep_docx.py <in.md> <out.docx>
"""
import re, sys, subprocess, zipfile, shutil, pathlib

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr)

def patch(path):
    tmp = pathlib.Path(str(path) + '.tmp')
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == 'word/styles.xml':
                s = data.decode('utf-8')
                # 默认字体 -> 宋体（中文）
                s = s.replace('<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Times New Roman"',
                              '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="宋体"')
                s = s.replace('<w:rFonts w:asciiTheme="minorHAnsi" w:hAnsiTheme="minorHAnsi" w:eastAsiaTheme="minorEastAsia"',
                              '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="宋体"')
                # 标题字体 -> 黑体
                s = re.sub(r'(w:styleId="Heading[1-6]".*?</w:style>)',
                           lambda m: m.group(1).replace('w:eastAsia="宋体"', 'w:eastAsia="黑体"'), s, flags=re.S)
                # 脚注文本字号小五(9pt)
                s = re.sub(r'(w:styleId="FootnoteText".*?<w:sz w:val=")(\d+)(")',
                           r'\g<1>18\g<3>', s, flags=re.S)
                data = s.encode('utf-8')
            elif item.filename == 'word/settings.xml':
                s = data.decode('utf-8')
                # 脚注：①②③ + 每页重编
                fn = ('<w:footnotePr><w:numFmt w:val="decimalEnclosedCircle"/>'
                      '<w:numRestart w:val="eachPage"/></w:footnotePr>')
                ins = False
                if '<w:footnotePr>' in s:
                    s = re.sub(r'<w:footnotePr>.*?</w:footnotePr>', fn, s, flags=re.S)
                elif '<w:compat' in s:
                    s = s.replace('<w:compat', fn + '<w:compat', 1)
                else:
                    s = s.replace('</w:settings>', fn + '</w:settings>')
                data = s.encode('utf-8')
            zout.writestr(item, data)
    shutil.move(tmp, path)

if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]
    run(['pandoc', src, '-o', out, '--from', 'markdown+footnotes', '--reference-doc', sys.argv[3]] if len(sys.argv) > 3
        else ['pandoc', src, '-o', out, '--from', 'markdown+footnotes'])
    patch(out)
    print('ok:', out)
