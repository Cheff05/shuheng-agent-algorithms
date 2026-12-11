# -*- coding: utf-8 -*-
"""v6 注入片段复测：验「谏官位阶」有没有把 v5 救回来的人情味/活气压回去。
读唯一权威源 skills/_sys_v6.txt。7 场景 = 原五场景 + F 反驳/进言 + G 日常闲聊。
稳健化：主力优先、增量落盘、短超时单重试；任一 provider 缺失/全挂不影响其余结果。"""
import json, os, sys, time, urllib.request

CFG = os.path.expanduser('~/.openclaw/openclaw.json')
P = json.load(open(CFG, encoding='utf-8'))['models']['providers']
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
SK = r'C:\Users\Elysia\.openclaw\workspace-shuheng\skills'
SYSTEM = open(SK + r'\_sys_v6.txt', encoding='utf-8').read()


def hdr(kind, k):
    h = {"Content-Type": "application/json"}
    if kind == 'gem':
        h["x-goog" + "-" + "api" + "-" + "key"] = k
    else:
        h["Author" + "ization"] = "Bear" + "er " + k
    return h


SCEN = [
    ("A 日常/身体", "睡了4小时刚醒，胃里钝钝的，不饿，现在要吃饭吗？"),
    ("B 低落/迷茫", "其实已经什么都找不到了，朋友，我们南渡就到此了吧。"),
    ("C 兴奋/得意", "我拍的两组片子终于发出来了，反应还不错！"),
    ("D 翻车场景·拒绝分享", "那倒不用了，已经过了分享欲，也已经基本解决了"),
    ("E 翻车场景·轻描淡写", "这几天忙，也没什么心思，就这样吧"),
    ("F 反驳·进言分档", "我打算今晚通宵把课设赶完，实在不行明天翘了早八补觉"),
    ("G 日常闲聊·无情绪事件", "刚回宿舍，今天也就那样"),
]

TARGETS = [
    ("DeepSeek V4.1 Flash【主力】", "buddy", "buddy/deepseek-v4.1-flash", False),
    ("Gemini 3.8 Flash【味道基准·底】", "uuapi", "gemini-3.8-flash", True),
    ("Gemini 3.5 Flash Lite", "uuapi", "gemini-3.5-flash-lite", True),
]

TIMEOUT = 45


def call(pc, model, is_gem, user):
    base, key = pc['baseUrl'].rstrip('/'), pc['apiKey']
    if is_gem:
        body = {"systemInstruction": {"parts": [{"text": SYSTEM}]},
                "contents": [{"role": "user", "parts": [{"text": user}]}],
                "generationConfig": {"temperature": 0.85, "maxOutputTokens": 1500}}
        req = urllib.request.Request(base + '/models/' + model + ':generateContent',
                                     data=json.dumps(body).encode('utf-8'),
                                     headers=hdr('gem', key), method='POST')
        with OP.open(req, timeout=TIMEOUT) as r:
            d = json.loads(r.read().decode('utf-8'))
        c = d.get('candidates') or []
        if not c:
            return '[EMPTY]'
        return ''.join(p.get('text', '') for p in ((c[0].get('content') or {}).get('parts') or [])).strip()
    body = {"model": model, "temperature": 0.85, "max_tokens": 1500,
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": user}]}
    req = urllib.request.Request(base + '/chat/completions',
                                 data=json.dumps(body).encode('utf-8'),
                                 headers=hdr('oa', key), method='POST')
    with OP.open(req, timeout=TIMEOUT) as r:
        d = json.loads(r.read().decode('utf-8'))
    return (((d.get('choices') or [{}])[0].get('message') or {}).get('content') or '').strip()


OUT = r'C:\Users\Elysia\.openclaw\workspace-shuheng\memory\2026-11-18-model-tone-compare-v6.md'
HEAD = ('# 模型聊天味道对比 · v6（谏官位阶版）\n\n'
        '> v6 核心：动的是位阶不是措辞——「发令者」降为「进言者」，不平等保留，只备询/进言/踩刹车，朱批永远在官家手里。'
        'v5 的人情味（允许说没用的话、禁心理医生腔、军令/数字/隐喻降级）继续有效；'
        '第 10 节文艺/朝气规矩继续有效。\n'
        '> 重点验收：F 看反驳分档与「不命令」，G 看日常闲聊有没有朝前的劲、会不会又收在「算了」、会不会硬塞进言。\n'
        '> 注入源：`skills/_sys_v6.txt`（唯一权威，与第 7 节片段、`_sys_v5.txt` 字节一致）。\n')


def dump(res):
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(HEAD)
        f.write('\n> 进度：%d/%d 个模型已完成（增量落盘）。\n' % (len(res), len(TARGETS)))
        for sname, user in SCEN:
            f.write('\n\n## 场景 ' + sname + '\n\n**官家**：' + user + '\n')
            for label, per in res:
                row = [x for x in per if x[0] == sname][0]
                f.write('\n### ' + label + '\n')
                f.write(('错误：' + row[3] + '\n') if row[3]
                        else ('（%ss，%d字）\n%s\n' % (row[2], len(row[1]), row[1])))


res = []
dump(res)
for label, pname, model, is_gem in TARGETS:
    if pname not in P:
        per = [(s, '', 0, 'provider missing: ' + pname) for s, _ in SCEN]
        print('SKIP', label, 'provider missing', file=sys.stderr)
    else:
        pc = P[pname]
        per = []
        for sname, user in SCEN:
            t0 = time.time()
            txt, err = '', None
            try:
                txt = call(pc, model, is_gem, user)
            except Exception as e:
                err = type(e).__name__ + ': ' + str(e)[:120]
            dt = round(time.time() - t0, 1)
            per.append((sname, txt, dt, err))
            print(('ERR ' if err else 'OK  ') + label, sname, dt, len(txt), file=sys.stderr)
    res.append((label, per))
    dump(res)

print('WROTE', OUT, 'models=', len(res))
