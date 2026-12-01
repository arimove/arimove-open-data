#!/usr/bin/env python3
"""Export tidy CSV tables, codebook.csv, SHA256SUMS, and datapackage.json from derived/results.json.

Standard library only. Output is deterministic (UTF-8, LF line endings, sorted keys).
Run:
  python3 -I heat-complaints/export_csv.py          # write derived/*.csv, SHA256SUMS, datapackage.json
  python3 -I heat-complaints/export_csv.py --check  # verify committed files match byte-for-byte
"""
import argparse
import csv
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DERIVED = os.path.join(HERE, 'derived')
DEFAULT_DATAPACKAGE = os.path.join(HERE, 'datapackage.json')

SRC_HPD = 'NYC HPD Complaints (ygpa-z7cr)'
SRC_PLUTO = 'NYC DCP PLUTO (64uk-42ks)'
SRC_NOAA = 'NOAA NCEI Central Park (USW00094728)'
SRC_HPD_PLUTO = 'NYC HPD Complaints (ygpa-z7cr); NYC DCP PLUTO (64uk-42ks)'
SRC_HPD_NOAA = 'NYC HPD Complaints (ygpa-z7cr); NOAA NCEI Central Park (USW00094728)'
SRC_ALL = 'NYC HPD Complaints (ygpa-z7cr); NYC DCP PLUTO (64uk-42ks); NOAA NCEI Central Park (USW00094728)'


def season_label(year):
    """Format winter start year 2025 as '2025-26'."""
    y = int(year)
    return '%04d-%02d' % (y, (y + 1) % 100)


def fmt_int(value):
    return '' if value is None else str(int(value))


def fmt_num(decimals):
    def _fmt(value):
        if value is None:
            return ''
        return ('%.' + str(decimals) + 'f') % float(value)
    return _fmt


def fmt_str(value):
    return '' if value is None else str(value)


def temp_band_5_label(low):
    lo = int(low)
    if lo == 5:
        return '<10'
    if lo == 65:
        return '65+'
    return '%d-%d' % (lo, lo + 4)


def build_winters(data):
    wa_by_w = {r['winter']: r for r in data['weather_adjusted']}
    rows = []
    for r in data['winters']:
        w = r['winter']
        wa = wa_by_w[w]
        merged = dict(r)
        merged['season'] = season_label(w)
        merged['weather_adjusted_expected'] = wa['expected_at_other_nine_winters_response']
        merged['weather_adjusted_actual'] = wa['actual']
        merged['weather_adjusted_ratio'] = wa['ratio']
        rows.append(merged)
    return rows


def build_persistence_by_count(data):
    rows = []
    specs = [
        ('last_4_pairs', '2021-22_to_2025-26', data['persistence_counts_last4']),
        ('all_9_pairs', '2016-17_to_2025-26', data['persistence_counts_all9']),
    ]
    for period, pairs_label, items in specs:
        for r in items:
            row = dict(r)
            row['period'] = period
            row['winter_pairs'] = pairs_label
            rows.append(row)
    return rows


def build_persistence_by_rate(data):
    order = [
        ('all_6plus_last4', 'all_6plus_last4'),
        ('all_6plus_all9', 'all_6plus_all9'),
        ('6plus_excl_condo_coop_last4', '6plus_excl_condo_coop_last4'),
        ('6-19', 'size_6-19_last4'),
        ('20-49', 'size_20-49_last4'),
        ('50-99', 'size_50-99_last4'),
        ('100+', 'size_100+_last4'),
    ]
    rows = []
    pr = data['persistence_rate']
    for src_key, segment_name in order:
        for r in pr[src_key]:
            row = dict(r)
            row['segment'] = segment_name
            rows.append(row)
    return rows


def build_temperature_bands(data):
    rows = []
    for r in data['by_low_5']:
        row = dict(r)
        row['low_temp_band_f'] = temp_band_5_label(r['low'])
        rows.append(row)
    return rows


def build_cold_day_order(data):
    return [dict(r) for r in data['cold_day_order']]


def build_daily_temp_complaints(data):
    return [
        {'daily_low_f': pt[0], 'complaints': pt[1], 'month': pt[2]}
        for pt in data['scatter']
    ]


def build_building_age(data):
    return [dict(r) for r in data['by_age']]


def build_building_size(data):
    return [dict(r) for r in data['size_bands']]


def build_apartments_by_band(data):
    rows = []
    for r in data['apartments']:
        row = dict(r)
        row['season'] = season_label(r['winter'])
        rows.append(row)
    return rows


def build_this_season_2026(data):
    ts = data['this_season']
    through = ts['through']
    rows = []
    for r in ts['by_last_winter']:
        row = dict(r)
        row['through_date'] = through
        rows.append(row)
    return rows


# Table specifications: single source of truth for CSVs, codebook.csv, and datapackage.json.
# Each column tuple: (csv_column, frictionless_type, unit, description, source, formatter, source_key)
TABLES = [
    {
        'filename': 'winters.csv',
        'name': 'winters',
        'title': 'Ten winters of NYC heat and hot water complaints (2016-17 to 2025-26)',
        'description': (
            'One row per NYC legal heat season (Oct 1 to May 31), joining citywide complaint totals, '
            'Central Park weather metrics, PLUTO building coverage, and weather-adjusted counterfactuals.'
        ),
        'builder': build_winters,
        'columns': [
            ('season', 'string', 'heat season', 'Heat season label (Oct 1 through May 31, e.g. 2025-26)', SRC_HPD, fmt_str, 'season'),
            ('winter_start_year', 'integer', 'year', 'Calendar year in which the Oct 1 heat season starts', SRC_HPD, fmt_int, 'winter'),
            ('complaints', 'integer', 'complaints', 'Deduplicated citywide heat and hot water complaints in the heat season', SRC_HPD, fmt_int, 'complaints'),
            ('lots_complaining', 'integer', 'tax lots', 'Distinct valid BBL tax lots with at least one complaint', SRC_HPD, fmt_int, 'lots'),
            ('hdd', 'integer', 'degF-days', 'Central Park heating degree days (base 65 degF) summed across Oct 1 to May 31', SRC_NOAA, fmt_int, 'hdd'),
            ('complaints_per_hdd', 'number', 'complaints/HDD', 'Total complaints divided by heating degree days', SRC_HPD_NOAA, fmt_num(1), 'per_hdd'),
            ('weather_adjusted_expected', 'integer', 'complaints', 'Counterfactual complaints expected given this winter daily lows at the other nine winters temperature response', SRC_HPD_NOAA, fmt_int, 'weather_adjusted_expected'),
            ('weather_adjusted_actual', 'integer', 'complaints', 'Actual complaints on non-gap heat-season days with valid NOAA temperatures', SRC_HPD_NOAA, fmt_int, 'weather_adjusted_actual'),
            ('weather_adjusted_ratio', 'number', 'ratio', 'Ratio of weather_adjusted_actual to weather_adjusted_expected', SRC_HPD_NOAA, fmt_num(2), 'weather_adjusted_ratio'),
            ('days_low_le_32', 'integer', 'days', 'Heat-season days with Central Park daily low <= 32 degF', SRC_NOAA, fmt_int, 'days_low_le_32'),
            ('days_low_lt_20', 'integer', 'days', 'Heat-season days with Central Park daily low < 20 degF', SRC_NOAA, fmt_int, 'days_low_lt_20'),
            ('coldest_low_f', 'integer', 'degF', 'Lowest Central Park daily minimum temperature during the heat season', SRC_NOAA, fmt_int, 'coldest_low'),
            ('missing_temp_days', 'integer', 'days', 'Heat-season days missing NOAA Central Park temperature observations', SRC_NOAA, fmt_int, 'missing_temp_days'),
            ('lot_days', 'integer', 'lot-days', 'Distinct (BBL, date) pairs with at least one complaint', SRC_HPD, fmt_int, 'lot_days'),
            ('lot_days_per_hdd', 'number', 'lot-days/HDD', 'Distinct complaining lot-days divided by heating degree days', SRC_HPD_NOAA, fmt_num(1), 'lot_days_per_hdd'),
            ('no_bbl_complaints', 'integer', 'complaints', 'Complaints missing a valid 10-digit NYC BBL (counted in citywide totals only)', SRC_HPD, fmt_int, 'no_bbl'),
            ('pct_matched_pluto', 'number', 'percent', 'Share of complaints whose BBL matches a PLUTO lot with >= 1 residential unit', SRC_HPD_PLUTO, fmt_num(1), 'pct_matched_pluto'),
            ('pct_in_3plus', 'number', 'percent', 'Share of complaints on non-NYCHA PLUTO lots with >= 3 residential units', SRC_HPD_PLUTO, fmt_num(1), 'pct_in_3plus'),
            ('pct_nycha_lots', 'number', 'percent', 'Share of complaints on PLUTO lots owned by NYCHA', SRC_HPD_PLUTO, fmt_num(1), 'pct_nycha_lots'),
            ('pct_1_2_unit_lots', 'number', 'percent', 'Share of complaints on non-NYCHA PLUTO lots with 1 or 2 residential units', SRC_HPD_PLUTO, fmt_num(1), 'pct_1_2_unit_lots'),
            ('pct_building_wide', 'number', 'percent', 'Share of complaints marked BUILDING-WIDE in unit_type', SRC_HPD, fmt_num(1), 'pct_building_wide'),
            ('pct_anonymous', 'number', 'percent', 'Share of complaints flagged anonymous by HPD', SRC_HPD, fmt_num(1), 'pct_anonymous'),
            ('pct_with_apartment', 'number', 'percent', 'Share of complaints carrying a normalized apartment label', SRC_HPD, fmt_num(1), 'pct_with_apartment'),
            ('lots_3plus_complaining', 'integer', 'tax lots', 'Count of non-NYCHA 3+ unit PLUTO lots with at least one complaint', SRC_HPD_PLUTO, fmt_int, 'lots_3plus_complaining'),
            ('pct_lots_3plus_complaining', 'number', 'percent', 'Share of all 171,942 non-NYCHA 3+ unit lots with at least one complaint', SRC_HPD_PLUTO, fmt_num(1), 'pct_lots_3plus_complaining'),
            ('pct_lots_6plus_complaining', 'number', 'percent', 'Share of all 67,942 non-NYCHA 6+ unit lots with at least one complaint', SRC_HPD_PLUTO, fmt_num(1), 'pct_lots_6plus_complaining'),
            ('pct_units_3plus_in_complaining_lots', 'number', 'percent', 'Share of apartments in non-NYCHA 3+ unit lots located in a complaining lot', SRC_HPD_PLUTO, fmt_num(1), 'pct_units_3plus_in_complaining_lots'),
            ('median_per_complaining_lot', 'number', 'complaints', 'Median complaints per complaining tax lot', SRC_HPD, fmt_num(1), 'median_per_complaining_lot'),
            ('mean_per_complaining_lot', 'number', 'complaints', 'Mean complaints per complaining tax lot', SRC_HPD, fmt_num(2), 'mean_per_complaining_lot'),
            ('apartments_filing_50plus', 'integer', 'apartments', 'Distinct normalized (BBL, apartment) pairs filing 50+ complaints in the winter', SRC_HPD, fmt_int, 'apartments_filing_50plus'),
            ('complaints_from_apartments_filing_50plus', 'integer', 'complaints', 'Total complaints filed by apartments with 50+ complaints in the winter', SRC_HPD, fmt_int, 'complaints_from_apartments_filing_50plus'),
            ('most_from_one_apartment', 'integer', 'complaints', 'Maximum complaints filed by a single normalized apartment in the winter', SRC_HPD, fmt_int, 'most_from_one_apartment'),
        ],
    },
    {
        'filename': 'persistence_by_count.csv',
        'name': 'persistence-by-count',
        'title': 'Next-winter complaint odds by prior-winter complaint count band',
        'description': (
            'Pooled year-to-year persistence for all 171,942 non-NYCHA 3+ unit tax lots, '
            'grouped by prior-winter complaint count band across the last 4 pairs (2021-22 to 2025-26) '
            'and all 9 pairs (2016-17 to 2025-26).'
        ),
        'builder': build_persistence_by_count,
        'columns': [
            ('period', 'string', 'category', 'Pooling window: last_4_pairs (2021-22 to 2025-26) or all_9_pairs (2016-17 to 2025-26)', SRC_HPD_PLUTO, fmt_str, 'period'),
            ('winter_pairs', 'string', 'heat seasons', 'Span of consecutive winter pairs included in the pool', SRC_HPD_PLUTO, fmt_str, 'winter_pairs'),
            ('prior_complaints_band', 'string', 'complaints', 'Prior-winter complaint count band (0, 1, 2-4, 5-9, 10-24, 25-49, 50+)', SRC_HPD_PLUTO, fmt_str, 'band'),
            ('avg_lots_per_pair', 'integer', 'tax lots', 'Average number of non-NYCHA 3+ unit lots in this band per consecutive winter pair', SRC_HPD_PLUTO, fmt_int, 'lots_per_pair'),
            ('pct_any_next', 'number', 'percent', 'Pooled share of lots receiving >= 1 complaint in the following winter', SRC_HPD_PLUTO, fmt_num(1), 'any_next'),
            ('pct_ge5_next', 'number', 'percent', 'Pooled share of lots receiving >= 5 complaints in the following winter', SRC_HPD_PLUTO, fmt_num(1), 'ge5_next'),
            ('pct_ge10_next', 'number', 'percent', 'Pooled share of lots receiving >= 10 complaints in the following winter', SRC_HPD_PLUTO, fmt_num(1), 'ge10_next'),
            ('min_pct_any_next', 'number', 'percent', 'Lowest single-pair share with >= 1 complaint next winter across pairs in the pool', SRC_HPD_PLUTO, fmt_num(1), 'min_any'),
            ('max_pct_any_next', 'number', 'percent', 'Highest single-pair share with >= 1 complaint next winter across pairs in the pool', SRC_HPD_PLUTO, fmt_num(1), 'max_any'),
            ('min_pct_ge10_next', 'number', 'percent', 'Lowest single-pair share with >= 10 complaints next winter across pairs in the pool', SRC_HPD_PLUTO, fmt_num(1), 'min_ge10'),
            ('max_pct_ge10_next', 'number', 'percent', 'Highest single-pair share with >= 10 complaints next winter across pairs in the pool', SRC_HPD_PLUTO, fmt_num(1), 'max_ge10'),
        ],
    },
    {
        'filename': 'persistence_by_rate.csv',
        'name': 'persistence-by-rate',
        'title': 'Next-winter complaint odds by prior-winter complaints per apartment (6+ unit lots)',
        'description': (
            'Year-to-year persistence normalized by building size (complaints per apartment) for 6+ unit '
            'non-NYCHA lots, overall, excluding condos/co-ops, and within each size band.'
        ),
        'builder': build_persistence_by_rate,
        'columns': [
            ('segment', 'string', 'category', 'Building subset and pooling window (all_6plus_last4, all_6plus_all9, 6plus_excl_condo_coop_last4, or size_*_last4)', SRC_HPD_PLUTO, fmt_str, 'segment'),
            ('prior_rate_band', 'string', 'complaints/apartment', 'Prior-winter complaints per residential unit band (0, under 0.1, 0.1-0.25, 0.25-0.5, 0.5-1, 1+)', SRC_HPD_PLUTO, fmt_str, 'band'),
            ('lot_winters', 'integer', 'lot-winters', 'Total lot-winter observations in this segment and prior rate band', SRC_HPD_PLUTO, fmt_int, 'lot_winters'),
            ('pct_any_next', 'number', 'percent', 'Share of lot-winters with any complaint (> 0) in the following winter', SRC_HPD_PLUTO, fmt_num(1), 'any_next'),
            ('pct_ge_0_25_next', 'number', 'percent', 'Share of lot-winters with >= 0.25 complaints per apartment in the following winter', SRC_HPD_PLUTO, fmt_num(1), 'ge_quarter_next'),
            ('pct_ge_0_50_next', 'number', 'percent', 'Share of lot-winters with >= 0.50 complaints per apartment in the following winter', SRC_HPD_PLUTO, fmt_num(1), 'ge_half_next'),
            ('median_next_rate', 'number', 'complaints/apartment', 'Median complaints per apartment in the following winter', SRC_HPD_PLUTO, fmt_num(3), 'median_next_rate'),
        ],
    },
    {
        'filename': 'temperature_bands.csv',
        'name': 'temperature-bands',
        'title': 'Daily heat complaints by 5 degF Central Park daily low band',
        'description': (
            'Distribution (median, Q1, Q3) of daily citywide heat and hot water complaints across '
            '2,426 non-gap heat-season days (2016-17 to 2025-26), grouped by 5 degF daily low temperature band.'
        ),
        'builder': build_temperature_bands,
        'columns': [
            ('low_temp_band_f', 'string', 'degF', 'Human-readable 5 degF daily minimum temperature band at Central Park (<10, 10-14, ..., 60-64, 65+)', SRC_NOAA, fmt_str, 'low_temp_band_f'),
            ('low_temp_key_f', 'integer', 'degF', 'Numeric band key used in results.json by_low_5 (5 represents <10 degF; 65 represents >=65 degF)', SRC_NOAA, fmt_int, 'low'),
            ('days', 'integer', 'days', 'Count of non-gap heat-season days in this temperature band across 10 winters', SRC_HPD_NOAA, fmt_int, 'days'),
            ('median_complaints', 'number', 'complaints/day', 'Median daily citywide complaints for days in this temperature band', SRC_HPD_NOAA, fmt_num(1), 'median'),
            ('q1_complaints', 'integer', 'complaints/day', '25th percentile daily citywide complaints in this temperature band', SRC_HPD_NOAA, fmt_int, 'q1'),
            ('q3_complaints', 'integer', 'complaints/day', '75th percentile daily citywide complaints in this temperature band', SRC_HPD_NOAA, fmt_int, 'q3'),
        ],
    },
    {
        'filename': 'cold_day_order.csv',
        'name': 'cold-day-order',
        'title': 'Boiler-startup decay across cold days at identical 35-44 degF lows',
        'description': (
            'Daily citywide complaints on 35-44 degF days grouped by the ordinal rank of the cold day '
            '(days with daily low < 45 degF counted from Oct 1 of each heat season).'
        ),
        'builder': build_cold_day_order,
        'columns': [
            ('nth_cold_day_band', 'string', 'ordinal day band', 'Ordinal rank of the < 45 degF day within its heat season counted from Oct 1 (1-3, 4-10, 11-20, 21-40, 41+)', SRC_NOAA, fmt_str, 'nth_cold_day'),
            ('days', 'integer', 'days', 'Count of 35-44 degF non-gap days falling in this ordinal cold-day band across 10 winters', SRC_HPD_NOAA, fmt_int, 'days'),
            ('median_complaints', 'number', 'complaints/day', 'Median daily citywide complaints on 35-44 degF days in this band', SRC_HPD_NOAA, fmt_num(1), 'median'),
            ('q1_complaints', 'integer', 'complaints/day', '25th percentile daily complaints in this band', SRC_HPD_NOAA, fmt_int, 'q1'),
            ('q3_complaints', 'integer', 'complaints/day', '75th percentile daily complaints in this band', SRC_HPD_NOAA, fmt_int, 'q3'),
            ('median_ratio_to_own_midwinter', 'number', 'ratio', 'Median ratio of each day complaints to that same winter Dec-Feb median at the same 5 degF low band', SRC_HPD_NOAA, fmt_num(2), 'median_ratio_to_own_midwinter'),
        ],
    },
    {
        'filename': 'daily_temp_complaints.csv',
        'name': 'daily-temp-complaints',
        'title': 'Daily Central Park low temperature and citywide heat complaints (2,426 days)',
        'description': (
            'One row per non-gap heat-season day across ten winters (2016-17 to 2025-26), '
            'giving Central Park daily low temperature, deduplicated complaint count, and calendar month.'
        ),
        'builder': build_daily_temp_complaints,
        'columns': [
            ('daily_low_f', 'integer', 'degF', 'Central Park daily minimum temperature (NOAA TMIN)', SRC_NOAA, fmt_int, 'daily_low_f'),
            ('complaints', 'integer', 'complaints', 'Deduplicated citywide heat and hot water complaints received that day', SRC_HPD, fmt_int, 'complaints'),
            ('month', 'integer', 'month (1-12)', 'Calendar month number (1-5 for Jan-May, 10-12 for Oct-Dec)', SRC_HPD, fmt_int, 'month'),
        ],
    },
    {
        'filename': 'building_age.csv',
        'name': 'building-age',
        'title': 'Heat complaints per 100 apartments by building construction era (2025-26)',
        'description': (
            'Complaint rates and condo/co-op share by PLUTO yearbuilt era across non-NYCHA 3+ unit lots '
            'with recorded construction year.'
        ),
        'builder': build_building_age,
        'columns': [
            ('built_era', 'string', 'construction era', 'PLUTO yearbuilt decade/era band (before 1900 through 2010 on)', SRC_PLUTO, fmt_str, 'built'),
            ('lots', 'integer', 'tax lots', 'Non-NYCHA 3+ unit tax lots in this construction era', SRC_PLUTO, fmt_int, 'lots'),
            ('units', 'integer', 'apartments', 'Total residential units (PLUTO unitsres) in this construction era', SRC_PLUTO, fmt_int, 'units'),
            ('complaints_per_100_apts', 'number', 'complaints/100 apts', 'Winter 2025-26 complaints per 100 residential apartments', SRC_HPD_PLUTO, fmt_num(1), 'per_100_apartments'),
            ('pct_lots_any_complaint', 'number', 'percent', 'Share of lots in this era with >= 1 complaint in winter 2025-26', SRC_HPD_PLUTO, fmt_num(1), 'pct_lots_any'),
            ('complaints_per_100_apts_3yr_mean', 'number', 'complaints/100 apts', '3-winter mean (2023-24 to 2025-26) complaints per 100 apartments', SRC_HPD_PLUTO, fmt_num(1), 'per_100_apartments_3yr_mean'),
            ('pct_units_condo_coop', 'number', 'percent', 'Share of apartments in condo (class R*) or co-op (classes C6, C8, D0, D4) lots', SRC_PLUTO, fmt_num(1), 'pct_units_condo_coop'),
            ('complaints_per_100_apts_excl_condo_coop', 'number', 'complaints/100 apts', 'Winter 2025-26 complaints per 100 apartments excluding condo and co-op lots', SRC_HPD_PLUTO, fmt_num(1), 'per_100_apartments_excl_condo_coop'),
            ('lots_excl_condo_coop', 'integer', 'tax lots', 'Non-NYCHA 3+ unit lots in this era excluding condo and co-op lots', SRC_PLUTO, fmt_int, 'lots_excl'),
            ('units_excl_condo_coop', 'integer', 'apartments', 'Residential units in this era excluding condo and co-op lots', SRC_PLUTO, fmt_int, 'units_excl'),
        ],
    },
    {
        'filename': 'building_size.csv',
        'name': 'building-size',
        'title': 'Heat complaints and rate percentiles by building unit-count band (2025-26)',
        'description': (
            'Winter 2025-26 complaint totals, concentration, and per-apartment rate percentiles across all '
            '171,942 non-NYCHA 3+ unit tax lots grouped by residential unit count.'
        ),
        'builder': build_building_size,
        'columns': [
            ('unit_band', 'string', 'apartments', 'PLUTO residential unit-count band (3-5, 6-19, 20-49, 50-99, 100+)', SRC_PLUTO, fmt_str, 'band'),
            ('lots', 'integer', 'tax lots', 'Non-NYCHA tax lots in this unit-count band', SRC_PLUTO, fmt_int, 'lots'),
            ('units', 'integer', 'apartments', 'Total residential units in this unit-count band', SRC_PLUTO, fmt_int, 'units'),
            ('complaints', 'integer', 'complaints', 'Total winter 2025-26 complaints on lots in this size band', SRC_HPD_PLUTO, fmt_int, 'complaints'),
            ('pct_lots_any_complaint', 'number', 'percent', 'Share of lots in this band with >= 1 complaint in winter 2025-26', SRC_HPD_PLUTO, fmt_num(1), 'pct_lots_any'),
            ('complaints_per_100_apts', 'number', 'complaints/100 apts', 'Winter 2025-26 complaints per 100 apartments in this band', SRC_HPD_PLUTO, fmt_num(1), 'per_100_apartments'),
            ('top10pct_lots_share_pct', 'number', 'percent', 'Share of the band complaints coming from the top 10% of lots in the band', SRC_HPD_PLUTO, fmt_num(1), 'top10pct_lots_share'),
            ('top1pct_lots_share_pct', 'number', 'percent', 'Share of the band complaints coming from the top 1% of lots in the band', SRC_HPD_PLUTO, fmt_num(1), 'top1pct_lots_share'),
            ('rate_p50', 'number', 'complaints/apartment', '50th percentile (median) complaints per apartment across all lots in the band (zeros included)', SRC_HPD_PLUTO, fmt_num(3), 'rate_p50'),
            ('rate_p75', 'number', 'complaints/apartment', '75th percentile complaints per apartment across all lots in the band', SRC_HPD_PLUTO, fmt_num(3), 'rate_p75'),
            ('rate_p90', 'number', 'complaints/apartment', '90th percentile complaints per apartment across all lots in the band', SRC_HPD_PLUTO, fmt_num(3), 'rate_p90'),
            ('rate_p95', 'number', 'complaints/apartment', '95th percentile complaints per apartment across all lots in the band', SRC_HPD_PLUTO, fmt_num(3), 'rate_p95'),
            ('rate_p99', 'number', 'complaints/apartment', '99th percentile complaints per apartment across all lots in the band', SRC_HPD_PLUTO, fmt_num(3), 'rate_p99'),
            ('pct_lots_rate_ge_0_5', 'number', 'percent', 'Share of lots in the band with >= 0.5 complaints per apartment in winter 2025-26', SRC_HPD_PLUTO, fmt_num(1), 'pct_lots_rate_ge_0.5'),
            ('pct_lots_rate_ge_1_0', 'number', 'percent', 'Share of lots in the band with >= 1.0 complaints per apartment in winter 2025-26', SRC_HPD_PLUTO, fmt_num(1), 'pct_lots_rate_ge_1'),
        ],
    },
    {
        'filename': 'apartments_by_band.csv',
        'name': 'apartments-by-band',
        'title': 'Distinct apartments named and single-caller concentration by complaint band (2023-24 to 2025-26)',
        'description': (
            'Distinct normalized apartments filing complaints and single-apartment share by lot complaint band '
            'for the three post-recording-change winters (2023-24 through 2025-26).'
        ),
        'builder': build_apartments_by_band,
        'columns': [
            ('season', 'string', 'heat season', 'Heat season label (2023-24, 2024-25, 2025-26)', SRC_HPD, fmt_str, 'season'),
            ('winter_start_year', 'integer', 'year', 'Calendar year in which the Oct 1 heat season starts', SRC_HPD, fmt_int, 'winter'),
            ('complaint_band', 'string', 'complaints', 'Lot complaint count band during that winter (1, 2-4, 5-9, 10-24, 25-49, 50+)', SRC_HPD, fmt_str, 'band'),
            ('lots', 'integer', 'tax lots', 'Complaining tax lots with valid BBL in this winter and complaint band', SRC_HPD, fmt_int, 'lots'),
            ('median_distinct_apts', 'number', 'apartments', 'Median number of distinct normalized apartments named per lot', SRC_HPD, fmt_num(1), 'median_distinct_apartments'),
            ('q1_distinct_apts', 'integer', 'apartments', '25th percentile of distinct normalized apartments named per lot', SRC_HPD, fmt_int, 'q1_distinct'),
            ('q3_distinct_apts', 'integer', 'apartments', '75th percentile of distinct normalized apartments named per lot', SRC_HPD, fmt_int, 'q3_distinct'),
            ('pct_lots_le_1_apt', 'number', 'percent', 'Share of lots with 0 or 1 distinct named apartments', SRC_HPD, fmt_num(1), 'pct_lots_one_or_zero_apartments'),
            ('pct_lots_lt_3_apts', 'number', 'percent', 'Share of lots with fewer than 3 distinct named apartments', SRC_HPD, fmt_num(1), 'pct_lots_under_3_apartments'),
            ('pct_lots_ge_5_apts', 'number', 'percent', 'Share of lots with 5 or more distinct named apartments', SRC_HPD, fmt_num(1), 'pct_lots_5plus_apartments'),
            ('median_top_apt_share', 'number', 'proportion (0-1)', 'Median share of a lot total complaints coming from its single most-frequent apartment', SRC_HPD, fmt_num(2), 'median_top_apartment_share'),
            ('pct_lots_one_apt_majority', 'number', 'percent', 'Share of lots where a single named apartment accounts for > 50% of complaints', SRC_HPD, fmt_num(1), 'pct_lots_one_apartment_majority'),
            ('pct_complaints_naming_apt', 'number', 'percent', 'Share of complaints in this band carrying a normalized apartment label', SRC_HPD, fmt_num(1), 'pct_complaints_naming_apartment'),
            ('pct_building_wide', 'number', 'percent', 'Share of complaints in this band marked BUILDING-WIDE', SRC_HPD, fmt_num(1), 'pct_building_wide'),
            ('median_share_of_apts_complaining_6plus', 'number', 'proportion (0-1)', 'Among 6+ unit non-NYCHA lots in this band, median ratio of distinct complaining apartments to PLUTO unitsres', SRC_HPD_PLUTO, fmt_num(2), 'median_share_of_apartments_complaining_6plus'),
        ],
    },
    {
        'filename': 'this_season_2026.csv',
        'name': 'this-season-2026',
        'title': 'Early 2026-27 season repeat rates by 2025-26 complaint band (Oct 1 - Nov 15, 2026)',
        'description': (
            'Out-of-sample check of early 2026-27 heat season complaints (Oct 1 through Nov 15, 2026) across '
            'all 171,942 non-NYCHA 3+ unit lots grouped by their prior-winter (2025-26) complaint band.'
        ),
        'builder': build_this_season_2026,
        'columns': [
            ('through_date', 'date', 'ISO-8601 date', 'Last date included in the early 2026-27 season window (Oct 1 through through_date)', SRC_HPD, fmt_str, 'through_date'),
            ('prior_winter_complaints_band', 'string', 'complaints', 'Lot complaint count band in winter 2025-26 (0, 1, 2-4, 5-9, 10-24, 25-49, 50+)', SRC_HPD_PLUTO, fmt_str, 'band'),
            ('lots', 'integer', 'tax lots', 'Count of non-NYCHA 3+ unit lots in this 2025-26 complaint band', SRC_HPD_PLUTO, fmt_int, 'lots'),
            ('pct_any_so_far', 'number', 'percent', 'Share of lots with >= 1 complaint in Oct 1 - Nov 15, 2026', SRC_HPD_PLUTO, fmt_num(1), 'any_so_far'),
            ('pct_ge5_so_far', 'number', 'percent', 'Share of lots with >= 5 complaints in Oct 1 - Nov 15, 2026', SRC_HPD_PLUTO, fmt_num(1), 'ge5_so_far'),
        ],
    },
]

CODEBOOK_COLUMNS = [
    ('file', 'string', 'CSV filename in heat-complaints/derived/'),
    ('column', 'string', 'Column header name in the CSV'),
    ('type', 'string', 'Frictionless Table Schema data type (string, integer, number, date)'),
    ('unit', 'string', 'Measurement unit or category label'),
    ('description', 'string', 'Plain-English definition of the column'),
    ('source', 'string', 'Upstream public dataset(s) used to compute the column'),
]


def render_csv_bytes(headers, row_iter):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(headers)
    for row in row_iter:
        writer.writerow(row)
    return buf.getvalue().encode('utf-8')


def sha256_bytes(blob):
    return hashlib.sha256(blob).hexdigest()


def build_all_artifacts(results_bytes):
    """Return (derived_files_map, datapackage_bytes) deterministically from results.json bytes.

    derived_files_map maps filename inside derived/ (excluding results.json) to UTF-8 bytes.
    """
    data = json.loads(results_bytes.decode('utf-8'))
    derived_files = {}
    codebook_rows = []
    resources = []

    for table in TABLES:
        rows = table['builder'](data)
        cols = table['columns']
        headers = [c[0] for c in cols]
        formatted_rows = [
            [formatter(r[src_key]) for (_, _, _, _, _, formatter, src_key) in cols]
            for r in rows
        ]
        blob = render_csv_bytes(headers, formatted_rows)
        filename = table['filename']
        derived_files[filename] = blob

        fields = []
        for col_name, col_type, unit, desc, source, _, _ in cols:
            codebook_rows.append([filename, col_name, col_type, unit, desc, source])
            fields.append({
                'name': col_name,
                'type': col_type,
                'description': desc,
                'unit': unit,
            })

        resources.append({
            'name': table['name'],
            'title': table['title'],
            'description': table['description'],
            'path': 'derived/' + filename,
            'profile': 'tabular-data-resource',
            'format': 'csv',
            'mediatype': 'text/csv',
            'encoding': 'utf-8',
            'bytes': len(blob),
            'hash': sha256_bytes(blob),
            'schema': {'fields': fields},
        })

    codebook_blob = render_csv_bytes([c[0] for c in CODEBOOK_COLUMNS], codebook_rows)
    derived_files['codebook.csv'] = codebook_blob
    resources.append({
        'name': 'codebook',
        'title': 'Column-level data dictionary for all derived CSV tables',
        'description': 'Machine-readable codebook documenting every column, type, unit, definition, and source across the derived CSV files.',
        'path': 'derived/codebook.csv',
        'profile': 'tabular-data-resource',
        'format': 'csv',
        'mediatype': 'text/csv',
        'encoding': 'utf-8',
        'bytes': len(codebook_blob),
        'hash': sha256_bytes(codebook_blob),
        'schema': {
            'fields': [
                {'name': name, 'type': ftype, 'description': desc}
                for name, ftype, desc in CODEBOOK_COLUMNS
            ]
        },
    })

    resources.append({
        'name': 'results-json',
        'title': 'Full derived aggregates JSON (47 top-level keys)',
        'description': 'Complete derived JSON output produced by analyze.py containing all figures, intermediate robustness checks, and lookup percentiles.',
        'path': 'derived/results.json',
        'profile': 'data-resource',
        'format': 'json',
        'mediatype': 'application/json',
        'encoding': 'utf-8',
        'bytes': len(results_bytes),
        'hash': sha256_bytes(results_bytes),
    })

    # SHA256SUMS covers every data file in derived/ (all exported CSVs + results.json), sorted.
    checksum_entries = {'results.json': sha256_bytes(results_bytes)}
    for name, blob in derived_files.items():
        checksum_entries[name] = sha256_bytes(blob)
    sha_lines = ['%s  %s\n' % (checksum_entries[name], name) for name in sorted(checksum_entries)]
    derived_files['SHA256SUMS'] = ''.join(sha_lines).encode('utf-8')

    datapackage = {
        'profile': 'tabular-data-package',
        'name': 'nyc-heat-complaints',
        'title': 'Ten winters of NYC heat and hot water complaints (2016-17 to 2025-26)',
        'description': (
            'Derived aggregate tables from 2,445,429 deduplicated NYC 311/HPD heat and hot water '
            'complaints (2,272,520 across ten full Oct-May winters), 171,942 non-NYCHA 3+ unit PLUTO '
            'tax lots, and NOAA Central Park daily temperatures. Snapshot pulled 2026-11-16.'
        ),
        'version': '2026.11.16',
        'homepage': 'https://arimove.com/nyc-heat-complaints',
        'contributors': [
            {
                'title': 'Arimove',
                'path': 'https://arimove.com',
                'role': 'author',
            }
        ],
        'licenses': [
            {
                'name': 'CC-BY-4.0',
                'title': 'Creative Commons Attribution 4.0 International',
                'path': 'https://creativecommons.org/licenses/by/4.0/',
            }
        ],
        'keywords': [
            'nyc',
            'housing',
            '311',
            'hpd',
            'heat',
            'hot-water',
            'pluto',
            'weather',
            'civic-data',
        ],
        'sources': [
            {
                'title': 'NYC HPD Housing Maintenance Code Complaints and Problems (ygpa-z7cr)',
                'path': 'https://data.cityofnewyork.us/resource/ygpa-z7cr',
            },
            {
                'title': 'NYC DCP PLUTO Primary Land Use Tax Lot Output (64uk-42ks)',
                'path': 'https://data.cityofnewyork.us/resource/64uk-42ks',
            },
            {
                'title': 'NYC HPD Buildings Subject to HPD Jurisdiction (kj4p-ruqc)',
                'path': 'https://data.cityofnewyork.us/resource/kj4p-ruqc',
            },
            {
                'title': 'NOAA NCEI Daily Summaries, Central Park Station (USW00094728)',
                'path': 'https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=USW00094728',
            },
        ],
        'resources': resources,
    }
    datapackage_bytes = (json.dumps(datapackage, indent=2) + '\n').encode('utf-8')
    return derived_files, datapackage_bytes


def export_all(results_path, derived_dir, datapackage_path, check=False):
    with open(results_path, 'rb') as f:
        results_bytes = f.read()

    derived_files, datapackage_bytes = build_all_artifacts(results_bytes)
    targets = [(os.path.join(derived_dir, name), blob) for name, blob in sorted(derived_files.items())]
    targets.append((datapackage_path, datapackage_bytes))

    if check:
        diffs = []
        for path, expected in targets:
            if not os.path.exists(path):
                diffs.append('missing: ' + path)
                continue
            with open(path, 'rb') as f:
                actual = f.read()
            if actual != expected:
                diffs.append('mismatch: ' + path)
        if diffs:
            for d in diffs:
                print(d, file=sys.stderr)
            return 1
        print('ok: all %d generated files match byte-for-byte' % len(targets))
        return 0

    os.makedirs(derived_dir, exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(datapackage_path)), exist_ok=True)
    for path, blob in targets:
        with open(path, 'wb') as f:
            f.write(blob)
        print('wrote', os.path.relpath(path, HERE), len(blob), 'bytes')
    return 0


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description='Deterministically export tidy CSVs, codebook.csv, SHA256SUMS, and datapackage.json from derived/results.json.'
    )
    parser.add_argument(
        '--results',
        default=os.path.join(DEFAULT_DERIVED, 'results.json'),
        help='Path to derived/results.json (default: %(default)s)',
    )
    parser.add_argument(
        '--derived-dir',
        default=DEFAULT_DERIVED,
        help='Directory to write exported CSVs and SHA256SUMS (default: %(default)s)',
    )
    parser.add_argument(
        '--datapackage',
        default=DEFAULT_DATAPACKAGE,
        help='Path to write Frictionless datapackage.json (default: %(default)s)',
    )
    parser.add_argument(
        '--check',
        action='store_true',
        help='Verify existing files match freshly generated output byte-for-byte without writing',
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    return export_all(args.results, args.derived_dir, args.datapackage, check=args.check)


if __name__ == '__main__':
    raise SystemExit(main())
