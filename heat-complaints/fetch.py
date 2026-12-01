#!/usr/bin/env python3
"""Download the raw inputs for the heat-complaint analysis into heat-complaints/raw/.

Standard library only. Re-running skips files that already exist.
Run:
  python3 -I heat-complaints/fetch.py
  python3 -I heat-complaints/fetch.py --end 2026-11-16
  SOCRATA_APP_TOKEN=... python3 -I heat-complaints/fetch.py

Sources
  HPD Housing Maintenance Code Complaints and Problems  data.cityofnewyork.us  ygpa-z7cr
  PLUTO (tax lots)                                      data.cityofnewyork.us  64uk-42ks
  Buildings Subject to HPD Jurisdiction                 data.cityofnewyork.us  kj4p-ruqc
  NOAA daily summaries, Central Park (USW00094728)      ncei.noaa.gov
"""
import argparse
import csv
import datetime as dt
import os
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, 'raw')
SODA = 'https://data.cityofnewyork.us/resource/'
FIRST = (2016, 10)   # first month fetched
END = '2026-11-16'   # complaints received before this date (the day the analysis was run)
PAGE_SIZE = 50000


def build_headers(url, app_token=None):
    """Build HTTP request headers, attaching X-App-Token for Socrata requests when configured."""
    headers = {'User-Agent': 'heat-analysis/1.0'}
    token = os.environ.get('SOCRATA_APP_TOKEN', '') if app_token is None else app_token
    token = token.strip()
    if token and url.startswith(SODA):
        headers['X-App-Token'] = token
    return headers


def get(url, dest, tries=6, app_token=None):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return False
    headers = build_headers(url, app_token=app_token)
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=300) as r:
                body = r.read()
            with open(dest + '.part', 'wb') as f:
                f.write(body)
            os.replace(dest + '.part', dest)
            print('ok', os.path.basename(dest), len(body), flush=True)
            return True
        except Exception as e:  # noqa: BLE001
            print('retry', os.path.basename(dest), e, flush=True)
            time.sleep(5 * (i + 1))
    raise SystemExit('failed: ' + url)


def soda(dataset, params, fmt='csv'):
    return SODA + dataset + '.' + fmt + '?' + urllib.parse.urlencode(params)


def count_csv_rows(path):
    """Return the number of data rows (excluding the header) in a CSV file."""
    with open(path, newline='', encoding='utf-8', errors='replace') as f:
        reader = csv.reader(f)
        if next(reader, None) is None:
            return 0
        return sum(1 for _ in reader)


def fetch_paged(dataset, base_params, prefix, raw_dir=RAW, page_size=PAGE_SIZE, fetcher=get):
    """Fetch all pages of a Socrata CSV dataset until a short or empty page is returned."""
    page = 0
    total_rows = 0
    while True:
        params = dict(base_params)
        params['$limit'] = page_size
        params['$offset'] = page * page_size
        url = soda(dataset, params)
        dest = os.path.join(raw_dir, '%s-%02d.csv' % (prefix, page))
        fetcher(url, dest)
        rows = count_csv_rows(dest)
        total_rows += rows
        if rows < page_size:
            break
        page += 1
    return page + 1, total_rows


def months(end=END):
    end_date = dt.date.fromisoformat(end)
    y, m = FIRST
    while (y, m) <= (end_date.year, end_date.month):
        ny, nm = (y + 1, 1) if m == 12 else (y, m + 1)
        yield '%04d-%02d-01' % (y, m), min('%04d-%02d-01' % (ny, nm), end)
        y, m = ny, nm


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description='Download raw NYC Open Data and NOAA inputs into heat-complaints/raw/.'
    )
    parser.add_argument(
        '--end',
        default=END,
        help='Fetch complaints received before YYYY-MM-DD and weather through YYYY-MM-DD (default: %(default)s)',
    )
    parser.add_argument(
        '--raw-dir',
        default=RAW,
        help='Directory to write raw downloaded files (default: %(default)s)',
    )
    parser.add_argument(
        '--workers',
        type=int,
        default=4,
        help='Concurrent download workers (default: %(default)s)',
    )
    args = parser.parse_args(argv)
    try:
        dt.date.fromisoformat(args.end)
    except ValueError as exc:
        parser.error('--end must be an ISO date YYYY-MM-DD: %s' % exc)
    if args.workers < 1:
        parser.error('--workers must be >= 1')
    return args


def main(argv=None):
    args = parse_args(argv)
    end = args.end
    raw_dir = args.raw_dir
    os.makedirs(raw_dir, exist_ok=True)

    jobs = []
    # 1. Heat and hot water problem rows, one file per month. A complaint can carry
    #    several problem rows; the analysis de-duplicates on complaint_id.
    cols = ('complaint_id,problem_id,received_date,bbl,building_id,borough,apartment,unit_type,'
            'space_type,problem_code,problem_duplicate_flag,complaint_anonymous_flag')
    for a, b in months(end):
        if a >= b:
            continue
        where = "major_category='HEAT/HOT WATER' AND received_date>='%s' AND received_date<'%s'" % (a, b)
        jobs.append((soda('ygpa-z7cr', {'$select': cols, '$where': where, '$order': 'problem_id', '$limit': 1000000}),
                     os.path.join(raw_dir, 'heat-%s.csv' % a[:7])))
    # 2. Daily high and low at Central Park.
    noaa = ('https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=USW00094728'
            '&startDate=2016-07-01&endDate=%s&dataTypes=TMIN,TMAX&units=standard&format=json' % end)
    jobs.append((noaa, os.path.join(raw_dir, 'temps.json')))
    # 3. Row counts by category and year, to document the category rename and coverage.
    jobs.append((soda('ygpa-z7cr', {'$select': 'major_category,date_extract_y(received_date) as y,count(*) as n,count(distinct complaint_id) as c',
                                    '$where': "major_category like '%HEAT%'", '$group': 'major_category,y', '$order': 'y'}, 'json'),
                 os.path.join(raw_dir, 'category-years.json')))

    # 4. PLUTO (every lot with >=1 residential unit) and HPD building list, paged until short/empty page.
    pcols = 'bbl,unitsres,unitstotal,yearbuilt,numfloors,numbldgs,bldgclass,ownername,landuse,borough'
    paged_tasks = [
        ('64uk-42ks', {'$select': pcols, '$where': 'unitsres>=1', '$order': 'bbl'}, 'pluto'),
        ('kj4p-ruqc', {'$order': 'buildingid'}, 'hpdbldg'),
    ]

    with ThreadPoolExecutor(args.workers) as ex:
        futures = [ex.submit(get, url, dest) for url, dest in jobs]
        for dataset, params, prefix in paged_tasks:
            futures.append(ex.submit(fetch_paged, dataset, params, prefix, raw_dir))
        for fut in futures:
            fut.result()


if __name__ == '__main__':
    main()
