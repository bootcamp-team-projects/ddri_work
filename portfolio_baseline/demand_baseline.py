"""Reproducible seasonal baseline; input columns station_id,timestamp, rentals."""
import argparse, csv, json, math
from collections import defaultdict
from datetime import datetime
from statistics import mean

def load(path):
    rows, seen = [], set()
    with open(path, encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not {"station_id","timestamp","rentals"} <= set(reader.fieldnames or []):
            raise ValueError("Required columns: station_id, timestamp, rentals")
        for line, row in enumerate(reader, 2):
            try:
                station = row["station_id"].strip()
                ts = datetime.fromisoformat(row["timestamp"])
                value = float(row["rentals"])
                if not station or not math.isfinite(value) or value < 0 or not value.is_integer() or ts.tzinfo is not None:
                    raise ValueError()
                if (station, ts) in seen:
                    raise ValueError("duplicate")
                seen.add((station, ts))
                rows.append((station, ts, int(value)))
            except (TypeError, ValueError, AttributeError) as exc:
                raise ValueError(f"Invalid or duplicate observation on line {line}") from exc
    if len({r[1] for r in rows}) < 2:
        raise ValueError("Need at least two distinct timestamps")
    return sorted(rows, key=lambda r:r[1])

def evaluate(rows):
    times = sorted({r[1] for r in rows})
    cutoff = times[max(1, int(len(times)*.8))]
    train = [r for r in rows if r[1] < cutoff]
    test = [r for r in rows if r[1] >= cutoff]
    seasonal, station = defaultdict(list), defaultdict(list)
    for key, ts, actual in train:
        seasonal[key, ts.weekday(), ts.hour].append(actual)
        station[key].append(actual)
    overall = mean(r[2] for r in train)
    predictions = []
    for key, ts, actual in test:
        vals = seasonal.get((key,ts.weekday(),ts.hour)) or station.get(key)
        pred = mean(vals) if vals else overall
        predictions.append((actual,pred))
    errors = [truth-pred for truth,pred in predictions]
    return {"model":"station weekday-hour historical mean","train_rows":len(train),
            "test_rows":len(test),"cutoff_local":cutoff.isoformat(),
            "mae":round(mean(abs(e) for e in errors),3),
            "rmse":round(math.sqrt(mean(e*e for e in errors)),3),
            "data_note":"Metrics apply only to supplied input; not a live forecast."}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--output")
    args = parser.parse_args()
    result = json.dumps(evaluate(load(args.csv)), ensure_ascii=False, indent=2)
    if args.output:
        with open(args.output,"w",encoding="utf-8") as handle:
            handle.write(result+"\n")
    print(result)

if __name__ == "__main__":
    main()
