# -*- coding: utf-8 -*-
"""v6 一致性校验：注入片段三处一致 / 换行与 BOM / v6 锚点齐全 / 军令残留。"""
import os, re, sys

ROOT = r'C:\Users\Elysia\.openclaw\workspace-shuheng'
SK = os.path.join(ROOT, 'skills')
PERSONA = os.path.join(SK, 'gemini38-chat-persona.md')
SYS6 = os.path.join(SK, '_sys_v6.txt')
SYS5 = os.path.join(SK, '_sys_v5.txt')
SOUL = os.path.join(ROOT, 'SOUL.md')
AGENTS = os.path.join(ROOT, 'AGENTS.md')
IDENT = os.path.join(ROOT, 'IDENTITY.md')
FILES = [SOUL, AGENTS, IDENT, PERSONA, SYS5, SYS6]

fails = []

# 1) 换行 / BOM
print('== 1. 换行与 BOM ==')
for p in FILES:
    b = open(p, 'rb').read()
    bom = b.startswith(b'\xef\xbb\xbf')
    crlf = b.count(b'\r\n')
    lf = b.count(b'\n') - crlf
    nl = 'CRLF' if crlf and not lf else ('LF' if lf and not crlf else 'MIXED')
    print('  %-34s %6dB  bom=%-5s nl=%s' % (os.path.basename(p), len(b), bom, nl))
    if nl == 'MIXED':
        fails.append('mixed newline: ' + p)

# 2) 三处注入片段一致
print('== 2. 注入片段三处一致 ==')
t = open(PERSONA, 'rb').read().decode('utf-8-sig').replace('\r\n', '\n')
a = t.index('## 7. 系统提示词注入片段')
b = t.index('## 8. 完整试写样张')
sec7 = t[a:b]
m = re.search(r'```text\n(.*?)\n```', sec7, re.S)
if not m:
    fails.append('SEC7 code block not found')
    sec7_body = ''
else:
    sec7_body = m.group(1).rstrip('\n')
s6 = open(SYS6, 'rb').read().decode('utf-8-sig').replace('\r\n', '\n').rstrip('\n')
s5 = open(SYS5, 'rb').read().decode('utf-8-sig').replace('\r\n', '\n').rstrip('\n')
print('  SEC7 block len=%d  SYS6 len=%d  SYS5 len=%d' % (len(sec7_body), len(s6), len(s5)))
for name, body in [('SEC7', sec7_body), ('SYS5', s5)]:
    ok = body == s6
    print('  %s == SYS6 : %s' % (name, ok))
    if not ok:
        fails.append('%s != SYS6' % name)
        # 打印首个差异位置
        n = min(len(body), len(s6))
        for i in range(n):
            if body[i] != s6[i]:
                print('    first diff @%d: %r vs %r' % (i, body[i:i+40], s6[i:i+40]))
                break
        else:
            print('    length differs only: tail=%r' % (body[n:] or s6[n:])[:80])

# 3) v6 锚点齐全
print('== 3. v6 锚点 ==')
ANCHORS = {
    SOUL: ['v6 位阶总纲（进言者', '收尾三态（v6 改写', '3.8 为底、谏官为表',
           '进言是第三态', '不许为了谏官腔改写成文言'],
    AGENTS: ['v6·2026-11-18 味道修订', '3.8 为底、谏官为表', 'v6 只动位阶'],
    IDENT: ['旧注入片段里并列的「大殿」自称停用', '不许乱码'],
    PERSONA: ['v6 谏官位阶修订 2026-11-18', '## 4. 进言动作库',
              '## 5. 用词库 & 进言语汇', '第三态', 'v6 新增教训',
              'verify_v6.py'],
    SYS6: ['【位阶·进言者', '【进言·第三态', '【进言语汇·分档', '万万不可', '姿态可借，道具不借'],
}
for p, keys in ANCHORS.items():
    txt = open(p, 'rb').read().decode('utf-8-sig')
    for k in keys:
        c = txt.count(k)
        print('  %-30s %-40s %d' % (os.path.basename(p), k[:38], c))
        if c == 0:
            fails.append('missing anchor %s in %s' % (k, os.path.basename(p)))

# 4) 军令残留扫描（列出，供人工判定是否属于「明示停用/历史记录」）
print('== 4. 军令/命令类词残留（需人工判定） ==')
PAT = re.compile(r'(发令|军令|命令|接管指挥权|现在立刻去|定性 → 拆解 → 发令|强制接管|立刻睡觉|去吃饭」)')
for p in FILES:
    txt = open(p, 'rb').read().decode('utf-8-sig').replace('\r\n', '\n')
    for i, ln in enumerate(txt.split('\n'), 1):
        if PAT.search(ln):
            s = ln.strip()
            print('  %-28s L%-4d %s' % (os.path.basename(p), i, s[:110]))

print()
if fails:
    print('FAILS=%d' % len(fails))
    for f in fails:
        print('  !!', f)
    sys.exit(1)
print('VERIFY-OK: 注入三处一致 / 换行 BOM 正常 / 锚点齐全')
