"""Validate plain data only. This module never imports or executes submitted files."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VERSION = 'awtrixcentre/v0.1'
REMOTE = 'https://raw.githubusercontent.com/IgniteCollections/AwtrixCentre-Plugins/main/catalog.json'
BUILTINS = ('ha-entity', 'weather', 'btc-usd')


def require(value, message='插件清单字段不符合规范'):
    if not value:
        raise ValueError(message)


def matches(pattern, value):
    return isinstance(value, str) and re.fullmatch(pattern, value)


def validate(p):
    require(isinstance(p, dict) and set(p) == {
        'apiVersion', 'id', 'version', 'name', 'source', 'display',
        'refreshSeconds', 'maxAgeSeconds'})
    require(p['apiVersion'] == VERSION, '不支持该清单版本')
    require(matches(r'[a-z][a-z0-9-]{1,31}', p['id']))
    require(matches(r'(?:0|[1-9][0-9]*)(?:[.](?:0|[1-9][0-9]*)){2}', p['version']))
    require(matches(r'[^\x00-\x1f\x7f]{1,64}', p['name']) and p['name'].strip())
    period, age = p['refreshSeconds'], p['maxAgeSeconds']
    require(type(period) is int and type(age) is int and 30 <= period <= age <= 86400,
            '刷新间隔应为 30 到 86400 秒，数据有效期不能更短')
    src, style = p['source'], p['display']
    require(isinstance(src, dict) and matches('[a-z][a-z0-9_]{1,47}', src.get('binding')))
    if src.get('provider') == 'ha.state':
        require(set(src) == {'provider','binding'})
    else:
        require(src.get('provider') == 'http.json' and set(src) == {'provider','binding','pointer'})
        require(matches(r'/(?:[^~]|~[01])*', src['pointer']) and len(src['pointer']) <= 256)
    require(isinstance(style, dict) and {'template','color'} <= set(style) <= {'template','color','decimals'})
    require(matches('#[a-fA-F0-9]{6}', style['color']))
    tpl = style['template']
    require(matches(r'[^{}]*\{value\}[^{}]*', tpl) and len(tpl) <= 48 and tpl.isascii()
            and tpl.isprintable(), '模板需包含一个 {value}，仅支持可打印英文、数字及符号')
    if 'decimals' in style:
        require(type(style['decimals']) is int and 0 <= style['decimals'] <= 6)
    require(len(json.dumps(p)) <= 4096, '清单过大')
    return p


def collection(items):
    require(isinstance(items,list) and 0 < len(items) <= 128, '目录无效')
    result = {}
    for item in items:
        key = validate(item)['id']
        require(key not in result, '目录存在重复标识')
        result[key] = item
    return result


def build():
    index = json.loads((ROOT/'index.json').read_text())
    require(index['apiVersion'] == VERSION)
    result = []
    for entry in index['plugins']:
        key = entry['id']
        require(matches('[a-z][a-z0-9-]{1,31}',key))
        require(entry['manifest'] == f'plugins/{key}/plugin.json')
        path = ROOT / entry['manifest']
        require(path.resolve() == path)
        item = validate(json.loads(path.read_text()))
        require(item['id'] == key and item['version'] == entry['version'])
        require(entry['status'] == ('builtin' if key in BUILTINS else 'available'))
        result.append(item)
    require(set(BUILTINS) <= collection(result).keys())
    return result


if __name__ == '__main__':
    if sys.argv[1:] == ['--build']:
        data = build()
        (ROOT/'catalog.json').write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
        print('目录已生成', len(data))
    elif len(sys.argv) == 2:
        print('清单有效', validate(json.loads(Path(sys.argv[1]).read_text()))['id'])
    else:
        sys.exit('python3 registry.py plugin.json | --build')
