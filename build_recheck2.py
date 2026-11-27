# -*- coding: utf-8 -*-
"""用重跑结果重建三份清单：全量 94 / 可用（包子用修复版替换两个旧条目）"""
import json, os

B = '/home/hermeswebui/.hermes/cache/scratch/runner'
final = json.load(open(os.path.join(B, 'final.json')))
BASE = 'https://cdn.jsdelivr.net/gh/morpuct/venera-sources-hub@main/manyue'

DESC = {
    'A': '直连可用', 'B': '直连可用（发现页异常，搜索正常）', 'C': '需代理才能访问',
    'D': '需登录后才能使用', 'E': '需人工过 Cloudflare 验证',
    'G': '自建书库，需填自己的服务器地址', 'H': '站点可达但脚本取不到内容（待更新）',
    'F': '站点已不可访问',
}
USABLE = 'ABCDG'
DROP = {'source_43.js', 'source_44.js'}   # 两个旧包子源，用修复版替代

BAOZI = {
    'name': '包子漫画（webmota 修复版）', 'key': 'baozi_webmota', 'version': '1.1.3',
    'url': f'{BASE}/baozi_webmota.js',
    'description': '直连可用｜实测 发现108/搜索10｜修正首页标题选择器；入口 cn.webmota.com，站点偏慢（首开 2~13 秒）',
}

def entry(r):
    g = r['结论'][0]
    d = DESC.get(g, '') + '｜实测 ' + r['直连①']
    if r['依据']:
        d += '｜' + r['依据'][:40]
    return {'name': r['名称'], 'key': r['key'], 'version': r['版本'],
            'url': f"{BASE}/{r['key']}.js", 'description': d}

allv = [entry(r) for r in final]
use = [entry(r) for r in final if r['结论'][0] in USABLE and r['文件'] not in DROP] + [BAOZI]
json.dump(allv, open('/tmp/hub/index.recheck.json', 'w'), ensure_ascii=False, indent=1)
json.dump(use, open('/tmp/hub/index.recheck.usable.json', 'w'), ensure_ascii=False, indent=1)
json.dump([BAOZI], open('/tmp/hub/index.baozi.json', 'w'), ensure_ascii=False, indent=1)
print('全量', len(allv), '｜可用', len(use), '（含包子修复版 1 条，已剔除 2 个旧包子源）')
print('可用清单前 2 条:', json.dumps(use[:2], ensure_ascii=False)[:160])
