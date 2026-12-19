"""Build a local SQLite database from validated public-directory snapshot JSON.
No personal health records are stored. Usage: python build_snapshot_db.py hospitals.json bikes.json output.sqlite
"""
import json, sqlite3, sys
from pathlib import Path
def build(hospitals, bikes, out):
    h=json.loads(Path(hospitals).read_text(encoding='utf-8'))
    b=json.loads(Path(bikes).read_text(encoding='utf-8'))
    with sqlite3.connect(out) as db:
        db.executescript("DROP TABLE IF EXISTS hospital_directory; DROP TABLE IF EXISTS bike_snapshot; CREATE TABLE hospital_directory (id INTEGER PRIMARY KEY, name TEXT NOT NULL, type TEXT, city TEXT, district TEXT, address TEXT NOT NULL); CREATE INDEX hospital_location ON hospital_directory(city,district); CREATE TABLE bike_snapshot (id TEXT PRIMARY KEY, name TEXT NOT NULL, capacity INTEGER CHECK(capacity>0), stock INTEGER CHECK(stock>=0), lat REAL, lng REAL, cluster INTEGER CHECK(cluster BETWEEN 0 AND 2));")
        db.executemany("INSERT INTO hospital_directory(name,type,city,district,address) VALUES(?,?,?,?,?)",[(r['name'],r['type'],r['city'],r['district'],r['address']) for r in h])
        db.executemany("INSERT INTO bike_snapshot VALUES(?,?,?,?,?,?,?)",[(r['id'],r['name'],r['capacity'],r['stock'],r['lat'],r['lng'],r['cluster']) for r in b])
        return db.execute("SELECT count(*) FROM hospital_directory").fetchone()[0],db.execute("SELECT count(*) FROM bike_snapshot").fetchone()[0]
if __name__=='__main__':
    print(build(*sys.argv[1:4]))
