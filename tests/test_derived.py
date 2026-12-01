#!/usr/bin/env python3
"""Stdlib-only validation suite for heat-complaints derived data, CSV exports, and scripts.

Run:
  python3 -m unittest discover -s tests -v
"""
import csv
import datetime as dt
import hashlib
import importlib.util
import json
import math
import os
import py_compile
import re
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_DIR = os.path.join(REPO_ROOT, 'heat-complaints')
DERIVED_DIR = os.path.join(DATASET_DIR, 'derived')
RESULTS_PATH = os.path.join(DERIVED_DIR, 'results.json')
CODEBOOK_PATH = os.path.join(DERIVED_DIR, 'codebook.csv')
SHA256SUMS_PATH = os.path.join(DERIVED_DIR, 'SHA256SUMS')
DATAPACKAGE_PATH = os.path.join(DATASET_DIR, 'datapackage.json')

EXPECTED_DATA_CSVS = [
    'winters.csv',
    'persistence_by_count.csv',
    'persistence_by_rate.csv',
    'temperature_bands.csv',
    'cold_day_order.csv',
    'daily_temp_complaints.csv',
    'building_age.csv',
    'building_size.csv',
    'apartments_by_band.csv',
    'this_season_2026.csv',
]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read_csv_rows(filename):
    path = os.path.join(DERIVED_DIR, filename)
    with open(path, 'r', encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)


def sha256_file(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


class TestScriptsCompile(unittest.TestCase):
    def test_scripts_py_compile(self):
        scripts = ['fetch.py', 'load.py', 'analyze.py', 'export_csv.py', 'render_charts.py']
        with tempfile.TemporaryDirectory() as tmpdir:
            for script in scripts:
                src = os.path.join(DATASET_DIR, script)
                self.assertTrue(os.path.isfile(src), 'missing script: ' + src)
                cfile = os.path.join(tmpdir, script + 'c')
                py_compile.compile(src, cfile=cfile, doraise=True)


class TestDerivedParityAndInvariants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(RESULTS_PATH, 'r', encoding='utf-8') as f:
            cls.results = json.load(f)
        with open(DATAPACKAGE_PATH, 'r', encoding='utf-8') as f:
            cls.datapackage = json.load(f)
        _, cls.codebook_rows = read_csv_rows('codebook.csv')

    def test_results_json_top_level_integrity(self):
        self.assertEqual(len(self.results), 47)
        self.assertEqual(self.results['rows']['complaints'], 2445429)
        self.assertEqual(self.results['universe']['lots_3plus'], 171942)
        winters_sum = sum(r['complaints'] for r in self.results['winters'])
        off_season_sum = sum(self.results['off_season_by_year'].values())
        this_season_n = self.results['this_season']['complaints']
        self.assertEqual(winters_sum, 2272520)
        self.assertEqual(winters_sum + off_season_sum + this_season_n, 2445429)

    def test_expected_csvs_present_utf8_lf(self):
        actual_csvs = sorted(f for f in os.listdir(DERIVED_DIR) if f.endswith('.csv'))
        expected_all = sorted(EXPECTED_DATA_CSVS + ['codebook.csv'])
        self.assertEqual(actual_csvs, expected_all)
        for name in actual_csvs:
            path = os.path.join(DERIVED_DIR, name)
            with open(path, 'rb') as f:
                raw = f.read()
            self.assertNotIn(b'\r', raw, 'CRLF found in ' + name)
            self.assertTrue(raw.endswith(b'\n'), 'missing trailing LF in ' + name)
            text = raw.decode('utf-8')
            rows = list(csv.reader(text.splitlines()))
            self.assertGreater(len(rows), 1, 'empty table: ' + name)
            ncols = len(rows[0])
            for idx, r in enumerate(rows[1:], 2):
                self.assertEqual(len(r), ncols, '%s line %d column count mismatch' % (name, idx))

    def test_winters_csv_parity(self):
        _, rows = read_csv_rows('winters.csv')
        self.assertEqual(len(rows), 10)
        self.assertEqual(sum(int(r['complaints']) for r in rows), 2272520)
        wa_by_w = {r['winter']: r for r in self.results['weather_adjusted']}
        for csv_r, json_r in zip(rows, self.results['winters']):
            w = json_r['winter']
            wa = wa_by_w[w]
            self.assertEqual(csv_r['season'], '%04d-%02d' % (w, (w + 1) % 100))
            self.assertEqual(int(csv_r['winter_start_year']), w)
            self.assertEqual(int(csv_r['complaints']), json_r['complaints'])
            self.assertEqual(int(csv_r['lots_complaining']), json_r['lots'])
            self.assertEqual(int(csv_r['hdd']), json_r['hdd'])
            self.assertEqual(float(csv_r['complaints_per_hdd']), float(json_r['per_hdd']))
            self.assertEqual(int(csv_r['weather_adjusted_expected']), wa['expected_at_other_nine_winters_response'])
            self.assertEqual(int(csv_r['weather_adjusted_actual']), wa['actual'])
            self.assertEqual(float(csv_r['weather_adjusted_ratio']), float(wa['ratio']))
            self.assertEqual(int(csv_r['days_low_le_32']), json_r['days_low_le_32'])
            self.assertEqual(int(csv_r['days_low_lt_20']), json_r['days_low_lt_20'])
            self.assertEqual(int(csv_r['coldest_low_f']), json_r['coldest_low'])
            self.assertEqual(int(csv_r['missing_temp_days']), json_r['missing_temp_days'])
            self.assertEqual(int(csv_r['lot_days']), json_r['lot_days'])
            self.assertEqual(float(csv_r['lot_days_per_hdd']), float(json_r['lot_days_per_hdd']))
            self.assertEqual(int(csv_r['no_bbl_complaints']), json_r['no_bbl'])
            self.assertEqual(float(csv_r['pct_matched_pluto']), float(json_r['pct_matched_pluto']))
            self.assertEqual(float(csv_r['pct_in_3plus']), float(json_r['pct_in_3plus']))
            self.assertEqual(float(csv_r['pct_nycha_lots']), float(json_r['pct_nycha_lots']))
            self.assertEqual(float(csv_r['pct_1_2_unit_lots']), float(json_r['pct_1_2_unit_lots']))
            self.assertEqual(float(csv_r['pct_building_wide']), float(json_r['pct_building_wide']))
            self.assertEqual(float(csv_r['pct_anonymous']), float(json_r['pct_anonymous']))
            self.assertEqual(float(csv_r['pct_with_apartment']), float(json_r['pct_with_apartment']))
            self.assertEqual(int(csv_r['lots_3plus_complaining']), json_r['lots_3plus_complaining'])
            self.assertEqual(float(csv_r['pct_lots_3plus_complaining']), float(json_r['pct_lots_3plus_complaining']))
            self.assertEqual(float(csv_r['pct_lots_6plus_complaining']), float(json_r['pct_lots_6plus_complaining']))
            self.assertEqual(float(csv_r['pct_units_3plus_in_complaining_lots']), float(json_r['pct_units_3plus_in_complaining_lots']))
            self.assertEqual(float(csv_r['median_per_complaining_lot']), float(json_r['median_per_complaining_lot']))
            self.assertEqual(float(csv_r['mean_per_complaining_lot']), float(json_r['mean_per_complaining_lot']))
            self.assertEqual(int(csv_r['apartments_filing_50plus']), json_r['apartments_filing_50plus'])
            self.assertEqual(int(csv_r['complaints_from_apartments_filing_50plus']), json_r['complaints_from_apartments_filing_50plus'])
            self.assertEqual(int(csv_r['most_from_one_apartment']), json_r['most_from_one_apartment'])

    def test_persistence_by_count_parity(self):
        _, rows = read_csv_rows('persistence_by_count.csv')
        expected = (
            [('last_4_pairs', r) for r in self.results['persistence_counts_last4']]
            + [('all_9_pairs', r) for r in self.results['persistence_counts_all9']]
        )
        self.assertEqual(len(rows), len(expected))
        for csv_r, (period, json_r) in zip(rows, expected):
            self.assertEqual(csv_r['period'], period)
            self.assertEqual(csv_r['prior_complaints_band'], json_r['band'])
            self.assertEqual(int(csv_r['avg_lots_per_pair']), json_r['lots_per_pair'])
            self.assertEqual(float(csv_r['pct_any_next']), float(json_r['any_next']))
            self.assertEqual(float(csv_r['pct_ge5_next']), float(json_r['ge5_next']))
            self.assertEqual(float(csv_r['pct_ge10_next']), float(json_r['ge10_next']))
            self.assertEqual(float(csv_r['min_pct_any_next']), float(json_r['min_any']))
            self.assertEqual(float(csv_r['max_pct_any_next']), float(json_r['max_any']))
            self.assertEqual(float(csv_r['min_pct_ge10_next']), float(json_r['min_ge10']))
            self.assertEqual(float(csv_r['max_pct_ge10_next']), float(json_r['max_ge10']))

    def test_persistence_by_rate_parity(self):
        _, rows = read_csv_rows('persistence_by_rate.csv')
        mapping = [
            ('all_6plus_last4', 'all_6plus_last4'),
            ('all_6plus_all9', 'all_6plus_all9'),
            ('6plus_excl_condo_coop_last4', '6plus_excl_condo_coop_last4'),
            ('6-19', 'size_6-19_last4'),
            ('20-49', 'size_20-49_last4'),
            ('50-99', 'size_50-99_last4'),
            ('100+', 'size_100+_last4'),
        ]
        expected = [(seg, r) for src_k, seg in mapping for r in self.results['persistence_rate'][src_k]]
        self.assertEqual(len(rows), len(expected))
        for csv_r, (seg, json_r) in zip(rows, expected):
            self.assertEqual(csv_r['segment'], seg)
            self.assertEqual(csv_r['prior_rate_band'], json_r['band'])
            self.assertEqual(int(csv_r['lot_winters']), json_r['lot_winters'])
            self.assertEqual(float(csv_r['pct_any_next']), float(json_r['any_next']))
            self.assertEqual(float(csv_r['pct_ge_0_25_next']), float(json_r['ge_quarter_next']))
            self.assertEqual(float(csv_r['pct_ge_0_50_next']), float(json_r['ge_half_next']))
            self.assertEqual(float(csv_r['median_next_rate']), float(json_r['median_next_rate']))

    def test_temperature_bands_and_daily_scatter_parity(self):
        _, tb_rows = read_csv_rows('temperature_bands.csv')
        self.assertEqual(len(tb_rows), len(self.results['by_low_5']))
        self.assertEqual(sum(int(r['days']) for r in tb_rows), 2426)
        for csv_r, json_r in zip(tb_rows, self.results['by_low_5']):
            self.assertEqual(int(csv_r['low_temp_key_f']), json_r['low'])
            self.assertEqual(int(csv_r['days']), json_r['days'])
            self.assertEqual(float(csv_r['median_complaints']), float(json_r['median']))
            self.assertEqual(int(csv_r['q1_complaints']), json_r['q1'])
            self.assertEqual(int(csv_r['q3_complaints']), json_r['q3'])

        headers, daily_rows = read_csv_rows('daily_temp_complaints.csv')
        self.assertEqual(headers, ['daily_low_f', 'complaints', 'month'])
        self.assertEqual(len(daily_rows), 2426)
        for csv_r, pt in zip(daily_rows, self.results['scatter']):
            self.assertEqual([int(csv_r['daily_low_f']), int(csv_r['complaints']), int(csv_r['month'])], pt)

    def test_cold_day_order_parity(self):
        _, rows = read_csv_rows('cold_day_order.csv')
        self.assertEqual(len(rows), len(self.results['cold_day_order']))
        for csv_r, json_r in zip(rows, self.results['cold_day_order']):
            self.assertEqual(csv_r['nth_cold_day_band'], json_r['nth_cold_day'])
            self.assertEqual(int(csv_r['days']), json_r['days'])
            self.assertEqual(float(csv_r['median_complaints']), float(json_r['median']))
            self.assertEqual(int(csv_r['q1_complaints']), json_r['q1'])
            self.assertEqual(int(csv_r['q3_complaints']), json_r['q3'])
            self.assertEqual(float(csv_r['median_ratio_to_own_midwinter']), float(json_r['median_ratio_to_own_midwinter']))

    def test_building_age_and_size_parity(self):
        _, age_rows = read_csv_rows('building_age.csv')
        self.assertEqual(len(age_rows), len(self.results['by_age']))
        for csv_r, json_r in zip(age_rows, self.results['by_age']):
            self.assertEqual(csv_r['built_era'], json_r['built'])
            self.assertEqual(int(csv_r['lots']), json_r['lots'])
            self.assertEqual(int(csv_r['units']), json_r['units'])
            self.assertEqual(float(csv_r['complaints_per_100_apts']), float(json_r['per_100_apartments']))
            self.assertEqual(float(csv_r['pct_lots_any_complaint']), float(json_r['pct_lots_any']))
            self.assertEqual(float(csv_r['complaints_per_100_apts_3yr_mean']), float(json_r['per_100_apartments_3yr_mean']))
            self.assertEqual(float(csv_r['pct_units_condo_coop']), float(json_r['pct_units_condo_coop']))
            self.assertEqual(float(csv_r['complaints_per_100_apts_excl_condo_coop']), float(json_r['per_100_apartments_excl_condo_coop']))
            self.assertEqual(int(csv_r['lots_excl_condo_coop']), json_r['lots_excl'])
            self.assertEqual(int(csv_r['units_excl_condo_coop']), json_r['units_excl'])

        _, size_rows = read_csv_rows('building_size.csv')
        self.assertEqual(len(size_rows), len(self.results['size_bands']))
        self.assertEqual(sum(int(r['lots']) for r in size_rows), self.results['universe']['lots_3plus'])
        self.assertEqual(sum(int(r['units']) for r in size_rows), self.results['universe']['units_3plus'])
        for csv_r, json_r in zip(size_rows, self.results['size_bands']):
            self.assertEqual(csv_r['unit_band'], json_r['band'])
            self.assertEqual(int(csv_r['lots']), json_r['lots'])
            self.assertEqual(int(csv_r['units']), json_r['units'])
            self.assertEqual(int(csv_r['complaints']), json_r['complaints'])
            self.assertEqual(float(csv_r['pct_lots_any_complaint']), float(json_r['pct_lots_any']))
            self.assertEqual(float(csv_r['complaints_per_100_apts']), float(json_r['per_100_apartments']))
            self.assertEqual(float(csv_r['top10pct_lots_share_pct']), float(json_r['top10pct_lots_share']))
            self.assertEqual(float(csv_r['top1pct_lots_share_pct']), float(json_r['top1pct_lots_share']))
            for p in ('50', '75', '90', '95', '99'):
                self.assertEqual(float(csv_r['rate_p' + p]), float(json_r['rate_p' + p]))
            self.assertEqual(float(csv_r['pct_lots_rate_ge_0_5']), float(json_r['pct_lots_rate_ge_0.5']))
            self.assertEqual(float(csv_r['pct_lots_rate_ge_1_0']), float(json_r['pct_lots_rate_ge_1']))

    def test_apartments_by_band_and_this_season_parity(self):
        _, apt_rows = read_csv_rows('apartments_by_band.csv')
        self.assertEqual(len(apt_rows), len(self.results['apartments']))
        for csv_r, json_r in zip(apt_rows, self.results['apartments']):
            w = json_r['winter']
            self.assertEqual(csv_r['season'], '%04d-%02d' % (w, (w + 1) % 100))
            self.assertEqual(int(csv_r['winter_start_year']), w)
            self.assertEqual(csv_r['complaint_band'], json_r['band'])
            self.assertEqual(int(csv_r['lots']), json_r['lots'])
            self.assertEqual(float(csv_r['median_distinct_apts']), float(json_r['median_distinct_apartments']))
            self.assertEqual(int(csv_r['q1_distinct_apts']), json_r['q1_distinct'])
            self.assertEqual(int(csv_r['q3_distinct_apts']), json_r['q3_distinct'])
            self.assertEqual(float(csv_r['pct_lots_le_1_apt']), float(json_r['pct_lots_one_or_zero_apartments']))
            self.assertEqual(float(csv_r['pct_lots_lt_3_apts']), float(json_r['pct_lots_under_3_apartments']))
            self.assertEqual(float(csv_r['pct_lots_ge_5_apts']), float(json_r['pct_lots_5plus_apartments']))
            self.assertEqual(float(csv_r['median_top_apt_share']), float(json_r['median_top_apartment_share']))
            self.assertEqual(float(csv_r['pct_lots_one_apt_majority']), float(json_r['pct_lots_one_apartment_majority']))
            self.assertEqual(float(csv_r['pct_complaints_naming_apt']), float(json_r['pct_complaints_naming_apartment']))
            self.assertEqual(float(csv_r['pct_building_wide']), float(json_r['pct_building_wide']))
            self.assertEqual(float(csv_r['median_share_of_apts_complaining_6plus']), float(json_r['median_share_of_apartments_complaining_6plus']))

        _, ts_rows = read_csv_rows('this_season_2026.csv')
        ts_json = self.results['this_season']
        self.assertEqual(len(ts_rows), len(ts_json['by_last_winter']))
        self.assertEqual(sum(int(r['lots']) for r in ts_rows), self.results['universe']['lots_3plus'])
        for csv_r, json_r in zip(ts_rows, ts_json['by_last_winter']):
            self.assertEqual(csv_r['through_date'], ts_json['through'])
            self.assertEqual(csv_r['prior_winter_complaints_band'], json_r['band'])
            self.assertEqual(int(csv_r['lots']), json_r['lots'])
            self.assertEqual(float(csv_r['pct_any_so_far']), float(json_r['any_so_far']))
            self.assertEqual(float(csv_r['pct_ge5_so_far']), float(json_r['ge5_so_far']))

    def test_codebook_and_datapackage_match_every_csv_column_and_type(self):
        cb_headers, _ = read_csv_rows('codebook.csv')
        self.assertEqual(cb_headers, ['file', 'column', 'type', 'unit', 'description', 'source'])

        cb_by_file = {}
        for r in self.codebook_rows:
            self.assertTrue(r['description'].strip(), 'blank codebook description: ' + str(r))
            self.assertTrue(r['source'].strip(), 'blank codebook source: ' + str(r))
            self.assertIn(r['type'], ('string', 'integer', 'number', 'date'))
            cb_by_file.setdefault(r['file'], []).append(r)

        self.assertEqual(sorted(cb_by_file.keys()), sorted(EXPECTED_DATA_CSVS))

        dp_resources = {r['path']: r for r in self.datapackage['resources']}
        self.assertEqual(self.datapackage['licenses'][0]['name'], 'CC-BY-4.0')
        self.assertGreaterEqual(len(self.datapackage['sources']), 4)

        for filename in EXPECTED_DATA_CSVS:
            headers, rows = read_csv_rows(filename)
            cb_cols = [r['column'] for r in cb_by_file[filename]]
            self.assertEqual(headers, cb_cols, 'codebook column mismatch for ' + filename)

            res = dp_resources.get('derived/' + filename)
            self.assertIsNotNone(res, 'missing datapackage resource for ' + filename)
            dp_fields = res['schema']['fields']
            self.assertEqual(headers, [f['name'] for f in dp_fields], 'datapackage field mismatch for ' + filename)
            self.assertEqual([r['type'] for r in cb_by_file[filename]], [f['type'] for f in dp_fields])

            full_path = os.path.join(DERIVED_DIR, filename)
            self.assertEqual(res['bytes'], os.path.getsize(full_path))
            self.assertEqual(res['hash'], sha256_file(full_path))

            # Validate every cell matches its declared type and bounds.
            for idx, row in enumerate(rows, 2):
                for field in dp_fields:
                    col = field['name']
                    ftype = field['type']
                    val = row[col]
                    self.assertNotEqual(val, '', '%s line %d col %s unexpected empty value' % (filename, idx, col))
                    if ftype == 'integer':
                        int(val)
                    elif ftype == 'number':
                        num = float(val)
                        self.assertFalse(math.isnan(num) or math.isinf(num))
                        if col.startswith('pct_') or col.endswith('_pct'):
                            self.assertGreaterEqual(num, 0.0)
                            self.assertLessEqual(num, 100.0)
                    elif ftype == 'date':
                        dt.date.fromisoformat(val)

        # Also verify codebook.csv and results.json entries in datapackage.json.
        for extra in ('codebook.csv', 'results.json'):
            res = dp_resources.get('derived/' + extra)
            self.assertIsNotNone(res, 'missing datapackage resource for ' + extra)
            full_path = os.path.join(DERIVED_DIR, extra)
            self.assertEqual(res['bytes'], os.path.getsize(full_path))
            self.assertEqual(res['hash'], sha256_file(full_path))
        self.assertEqual([f['name'] for f in dp_resources['derived/codebook.csv']['schema']['fields']], cb_headers)

    def test_sha256sums_matches_every_file_in_derived(self):
        with open(SHA256SUMS_PATH, 'r', encoding='utf-8') as f:
            lines = [line.rstrip('\n') for line in f if line.strip()]
        recorded = {}
        for line in lines:
            parts = line.split('  ')
            self.assertEqual(len(parts), 2, 'invalid SHA256SUMS line: ' + line)
            digest, relname = parts
            self.assertRegex(digest, r'^[0-9a-f]{64}$')
            recorded[relname] = digest
        actual_files = sorted(f for f in os.listdir(DERIVED_DIR) if f != 'SHA256SUMS')
        self.assertEqual(list(recorded.keys()), actual_files, 'SHA256SUMS file list must be sorted and complete')
        for fname, digest in recorded.items():
            self.assertEqual(digest, sha256_file(os.path.join(DERIVED_DIR, fname)), 'checksum mismatch: ' + fname)

    def test_export_csv_is_byte_deterministic(self):
        script = os.path.join(DATASET_DIR, 'export_csv.py')
        proc = subprocess.run([sys.executable, '-I', script, '--check'], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_derived = os.path.join(tmpdir, 'derived')
            tmp_dp = os.path.join(tmpdir, 'datapackage.json')
            proc2 = subprocess.run(
                [sys.executable, '-I', script, '--results', RESULTS_PATH,
                 '--derived-dir', tmp_derived, '--datapackage', tmp_dp],
                capture_output=True, text=True,
            )
            self.assertEqual(proc2.returncode, 0, msg=proc2.stdout + proc2.stderr)
            for fname in os.listdir(tmp_derived):
                with open(os.path.join(tmp_derived, fname), 'rb') as f1, \
                     open(os.path.join(DERIVED_DIR, fname), 'rb') as f2:
                    self.assertEqual(f1.read(), f2.read(), 'non-deterministic file: ' + fname)
            with open(tmp_dp, 'rb') as f1, open(DATAPACKAGE_PATH, 'rb') as f2:
                self.assertEqual(f1.read(), f2.read(), 'non-deterministic datapackage.json')

    def test_zero_pii_or_leakage_in_derived(self):
        bbl_re = re.compile(r'\b[1-5]\d{9}\b')
        home_path_re = re.compile(r'(?:/[Uu]sers/|/home/|[A-Za-z]:\\[Uu]sers\\)')
        for fname in sorted(os.listdir(DERIVED_DIR)):
            path = os.path.join(DERIVED_DIR, fname)
            with open(path, 'r', encoding='utf-8') as f:
                text = f.read()
            self.assertIsNone(home_path_re.search(text), 'local home path found in derived/' + fname)
            if fname != 'SHA256SUMS':
                self.assertIsNone(bbl_re.search(text), 'potential 10-digit BBL found in derived/' + fname)
        with open(DATAPACKAGE_PATH, 'r', encoding='utf-8') as f:
            dp_text = f.read()
        self.assertIsNone(home_path_re.search(dp_text), 'local home path found in datapackage.json')


class TestFetchHelpers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fetch = load_module('fetch_mod', os.path.join(DATASET_DIR, 'fetch.py'))

    def test_build_headers_socrata_token_scoping(self):
        soda_url = self.fetch.soda('64uk-42ks', {'$limit': 1})
        noaa_url = 'https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries'
        h_soda = self.fetch.build_headers(soda_url, app_token='test-token-123')
        self.assertEqual(h_soda.get('X-App-Token'), 'test-token-123')
        h_noaa = self.fetch.build_headers(noaa_url, app_token='test-token-123')
        self.assertNotIn('X-App-Token', h_noaa)
        h_empty = self.fetch.build_headers(soda_url, app_token='')
        self.assertNotIn('X-App-Token', h_empty)

    def test_months_respects_end_flag(self):
        ms = list(self.fetch.months('2017-01-15'))
        self.assertEqual(ms, [
            ('2016-10-01', '2016-11-01'),
            ('2016-11-01', '2016-12-01'),
            ('2016-12-01', '2017-01-01'),
            ('2017-01-01', '2017-01-15'),
        ])
        args = self.fetch.parse_args(['--end', '2026-12-01'])
        self.assertEqual(args.end, '2026-12-01')

    def test_fetch_paged_unbounded_until_short_page(self):
        # Simulate 22 full pages + 1 short page (> old range(20) cap) to verify no silent truncation.
        page_size = 3
        total_records = 22 * page_size + 1
        calls = []

        def fake_fetcher(url, dest):
            calls.append(url)
            if os.path.exists(dest) and os.path.getsize(dest) > 0:
                return False
            idx = int(os.path.basename(dest).rsplit('-', 1)[1].split('.')[0])
            start = idx * page_size
            end = min(total_records, start + page_size)
            with open(dest, 'w', encoding='utf-8', newline='') as f:
                f.write('id\n')
                for n in range(start, end):
                    f.write('%d\n' % n)
            return True

        with tempfile.TemporaryDirectory() as tmpdir:
            pages, rows = self.fetch.fetch_paged(
                '64uk-42ks', {'$order': 'bbl'}, 'pluto',
                raw_dir=tmpdir, page_size=page_size, fetcher=fake_fetcher,
            )
            self.assertEqual(pages, 23)
            self.assertEqual(rows, total_records)
            self.assertEqual(len(calls), 23)


if __name__ == '__main__':
    unittest.main()
