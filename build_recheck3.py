# -*- coding: utf-8 -*-
"""重建三份清单：全量 94 / 可用（两个旧包子条目替换为修好的 App 版）/ 包子单条"""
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
DROP = {'source_43.js', 'source_44.js'}   # 两条旧包子源：目录页改版后取不到章节，用 App 目录版替代

BAOZI = {
    'name': '包子漫画（App 目录）', 'key': 'baozi_app', 'version': '1.2.0',
    'url': f'{BASE}/baozi_app.js',
    'description': '直连可用｜实测 发现108/搜索10/目录287话/单话163图｜目录改读 App 详情页，正文走 appcn.baozimhapp 通道；网页端点开只有 1 页，别用网页入口',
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
print('全量', len(allv), '｜可用', len(use), '｜包子单条', 1)
