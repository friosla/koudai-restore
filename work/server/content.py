"""Compile the editable content once and share an immutable catalogue between sessions."""
import json
import os
import sqlite3
import tempfile
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'data'
TABLES = 'maps portals npcs dialogue quests chests systems items shops monsters pets mercenaries levels formulas commerce broadcasts shortcuts'.split()


def compile_content():
    rows = {t: json.loads((DATA/'src'/f'{t}.json').read_text()) for t in TABLES}
    tables = {t: {r['id']: r for r in records} for t, records in rows.items()}
    def point(scene, xy):
        m = tables['maps'][scene]
        assert 0 <= xy[0] < m['w'] and 0 <= xy[1] < m['h'], (scene, xy)
    for p in rows['portals']:
        point(p['scene'], (p['x'], p['y']))
        point(p['dest'], p['arrival'])
    for n in rows['npcs']:
        if n['pos'] is not None:
            point(n['scene'], n['pos'])
    for q in rows['quests']:
        assert q['previous'] + 1 == int(q['id'])
        assert q['scene'] in tables['maps']
        if q['npc']:
            assert tables['npcs'][str(q['npc'])]['scene'] == q['scene']
    for q in rows['quests'] + rows['chests']:
        assert all(str(n) in tables['dialogue'] for n in q['dialogue'])
        assert q['items'].keys() <= tables['items'].keys()
    handle, tmp = tempfile.mkstemp(dir=DATA, suffix='.building')
    os.close(handle)
    try:
        db = sqlite3.connect(tmp)
        try:
            db.executescript((DATA/'schema.sql').read_text())
            with db:
                for t in TABLES:
                    db.executemany(f'INSERT INTO {t}(id,source,entry) VALUES(?,?,?)',
                                   [(r['id'], r['source'], json.dumps(r,ensure_ascii=False)) for r in rows[t]])
        finally:
            db.close()
        os.replace(tmp, DATA/'content.db')
    finally:
        Path(tmp).unlink(missing_ok=True)
    return sum(map(len,rows.values()))


@lru_cache(maxsize=1)
def catalogue():
    path = DATA/'content.db'
    if not path.exists() or any(p.stat().st_mtime_ns > path.stat().st_mtime_ns for p in [DATA/'schema.sql', *(DATA/'src').glob('*.json')]):
        compile_content()
    with sqlite3.connect(f'{path.as_uri()}?mode=ro', uri=True) as db:
        return {t: {k: json.loads(v) for k,v in db.execute(f'SELECT id,entry FROM {t}')} for t in TABLES}
