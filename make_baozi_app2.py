# -*- coding: utf-8 -*-
"""生成 baozi_app.js：以原版（App 阅读路径）为底，并入修订版的发现/搜索实现，再换掉详情解析"""
import re

M = '/home/hermeswebui/.hermes/cache/scratch/manyue/'
a = open(M + 'source_43.js', encoding='utf-8').read()   # 原版：loadEp 走 appcn /baozimhapp/
b = open(M + 'source_44.js', encoding='utf-8').read()   # 修订版：发现 108 / 搜索 10

def seg(s, start, end):
    i = s.index(start); j = s.index(end, i); return s[i:j]

# 1 并入修订版的 request 助手 + categoryComics + search
req_helper = seg(b, '  async request(url, method = "GET"', '\n  get account() {')
a = a.replace('  name = "包子漫画";', req_helper + '  name = "包子漫画";', 1)
helpers = '''  text(element) {
    return element ? element.text.trim() : "";
  }

  parseCards(document) {
    return document.querySelectorAll("div.comics-card").map(e => this.parseComic(e)).filter(Boolean);
  }

'''
a = a.replace('  name = "包子漫画";', helpers + '  name = "包子漫画";', 1)
a = a.replace(seg(a, '  categoryComics = {', '  search = {'), seg(b, '  categoryComics = {', '  search = {'))
a = a.replace(seg(a, '  search = {', '  favorites = {'), seg(b, '  search = {', '  comic = {'))

# 2 详情页（目录）改读 App 详情页
new_loadinfo = '''    loadInfo: async (id) => {
      // 网页详情页已改前端渲染（章节列表取不到），改读 App 详情页的服务端渲染结果
      let res = await Network.get(`https://appcn.baozimh.com/baozimhapp/comic/${id}`, {
        "User-Agent": this.userAgent,
        Referer: "https://appcn.baozimh.com/",
        "cache-time": "no",
      });
      if (res.status !== 200) throw "包子：App 详情页返回 " + res.status;
      const html = String(res.body || "");
      const pick = (name) => {
        const m = html.match(new RegExp('<meta[^>]+(?:property|name)="' + name + '"[^>]+content="([^"]*)"', "i"));
        return m ? m[1].trim() : "";
      };
      let title = pick("og:novel:book_name") || pick("og:title") || id;
      let cover = pick("og:image");
      let author = pick("og:novel:author") || "未知";
      let description = pick("og:description") || "";
      let updateTime = pick("og:novel:update_time") || pick("og:novel:latest_chapter_name");
      const items = new Map();
      const re = /send_app_msg\\('call_page', \\['chapter', '([^']+)', (\\d+), (\\d+)\\]\\)[\\s\\S]{0,400}?<span[^>]*>([^<]*)<\\/span>/g;
      let m;
      while ((m = re.exec(html)) !== null) {
        const sec = Number(m[2]), num = Number(m[3]);
        const name = m[4].replace(/\\s+/g, " ").trim();
        items.set(sec + "_" + num, { sec: sec, num: num, name: name });
      }
      if (items.size === 0) throw "包子：App 详情页没解析出章节，站点结构可能又变了。";
      const ordered = [...items.values()].sort((x, y) => x.sec - y.sec || x.num - y.num);
      let chapters = new Map();
      for (const c of ordered) chapters.set(c.sec + "_" + c.num, c.name);
      return new ComicDetails({
        title: title,
        cover: cover,
        description: description,
        tags: { 作者: [author] },
        chapters: chapters,
        recommend: [],
        updateTime: updateTime,
      });
    },'''
a = a[:a.index('    loadInfo: async (id) => {')] + new_loadinfo + '\n' + a[a.index('    loadEp: async (comicId, epId) => {'):]

# 3 发现页：首页分组容器改版，直接用 comics-card 全量解析
i = a.index('  explore = [')
j = a.index('\n  ];', i) + len('\n  ];\n')
new_explore = '''  explore = [
    {
      title: "包子漫画",
      type: "singlePageWithMultiPart",
      load: async () => {
        const res = await Network.get(this.baseUrl, { "User-Agent": this.userAgent, "cache-time": "no" });
        if (res.status !== 200) throw "Invalid status code: " + res.status;
        const document = new HtmlDocument(String(res.body || ""));
        const comics = document.querySelectorAll("div.comics-card").map((e) => this.parseComic(e)).filter(Boolean);
        if (comics.length === 0) throw "包子：首页没有解析到漫画列表。";
        return { 推荐: comics };
      },
    },
  ];
'''
a = a[:i] + new_explore + a[j:]

# 4 身份标识
a = a.replace('  name = "包子漫画";', '  name = "包子漫画（App 目录）";', 1)
a = a.replace('  key = "baozi";', '  key = "baozi_app";', 1)
a = re.sub(r'  version = "[^"]+";', '  version = "1.2.0";', a, count=1)

open(M + 'baozi_app.js', 'w', encoding='utf-8').write(a)
print('baozi_app.js', len(a), '字节 | request:', 'async request' in a, '| 目录段:', 'send_app_msg' in a)
