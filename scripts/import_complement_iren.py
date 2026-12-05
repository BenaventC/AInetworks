#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Import the three complementIren CSVs into the enterprises table.

Sources (student research batches, reliability ~0.60-0.80, facts dated 2025-2026):
  - complementIren/ISE_Licia_Shi.csv                      (aviation AI, English, canonical schema)
  - complementIren/Video_Game_Publishers_Key_Players_guerreau.csv (video game publishers, English, ';' delimited)
  - complementIren/acteurs_business_intelligence_ (1).csv (BI vendors, French -> curated English)
  - complementIren/companies_ai_neuroscience_psychology.csv (AI x neuroscience/psychology, English)
  Applied source files may be moved to complementIren/Archives_Iren/ (fallback handled).

Policy (conventions.md + database-completion skill):
  - preview by default, write with --apply (single transaction)
  - new records: is_validated = 3, English text, controlled sector labels only
  - existing records: fill missing fields only, except explicitly justified
    replacements (more recent volatile financials, stub descriptions, name typos)
  - monetary values in USD millions (EUR x 1.13, consistent with source notes)
  - unknown values stored as NULL, never inferred

Audit written to exports/complement_iren_import_audit.json
"""
import argparse
import csv
import json
import os
import re
import sqlite3
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'database.db')
FOLDER = os.path.join(ROOT, 'Complement_data', 'complement_Iren')
AUDIT_PATH = os.path.join(ROOT, 'exports', 'complement_iren_import_audit.json')
EUR = 1.13
SOURCE_TAG = 'scripts/import_complement_iren.py'

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from setup_change_log import ensure_change_log, set_context, reset_context  # noqa: E402

# --------------------------------------------------------------------------- helpers

def norm_name(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'\b(inc|corp|corporation|ltd|llc|sa|ag|gmbh|co|group|holdings|holding|international|technologies|technology|plc)\b', '', s)
    return re.sub(r'[^a-z0-9]', '', s)


def load_ontology():
    labels = set()
    path = os.path.join(ROOT, 'public', 'sector_ontology.csv')
    with open(path, encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            labels.add(row['canonical_label'])
    return labels


def num(v):
    if v is None:
        return None
    v = str(v).strip()
    if v in ('', 'NA', 'N/A', 'N/D', 'Non communiqué', 'null', 'None'):
        return None
    try:
        return float(v)
    except ValueError:
        return None


def num_eu(v):
    """Numeric with European decimal comma (robotics-companies-corrected.csv)."""
    if v is None:
        return None
    v = str(v).strip().replace(' ', '')
    if v in ('', 'NA', 'N/A', 'N/D'):
        return None
    try:
        return float(v.replace(',', '.'))
    except ValueError:
        return None


def first_year(v):
    """Extract the first plausible 4-digit year from free text."""
    m = re.search(r'\b(1[89]\d\d|20\d\d)\b', str(v or ''))
    return int(m.group(1)) if m else None


def clean_country(v):
    """Canonical single country: strip parentheticals, keep primary of 'A / B'."""
    if not v:
        return None
    v = re.sub(r'\([^)]*\)', '', str(v))
    v = v.split('/')[0].strip().rstrip(',')
    return v or None


def clean_list(v):
    """Strip parenthetical qualifiers and normalise separators of entity lists."""
    if not v or str(v).strip() in ('', 'NA'):
        return None
    v = re.sub(r'\([^)]*\)', '', str(v))
    v = v.replace(' / ', ', ').replace(';', ',')
    parts = [p.strip(' .') for p in v.split(',')]
    parts = [p for p in parts if p and p.upper() not in ('NA', 'N/A', 'N/D', 'NONE')]
    seen, out = set(), []
    for p in parts:
        if p.lower() not in seen:
            seen.add(p.lower())
            out.append(p)
    return ', '.join(out) if out else None


def clean_city(v):
    """City from free text: strip parentheticals and region suffix, NA -> None."""
    if not v:
        return None
    v = re.sub(r'\([^)]*\)', '', str(v)).split(',')[0].strip()
    if not v or v.upper() in ('NA', 'N/A', 'N/D'):
        return None
    return v


def read_csv(filename, delimiter, encoding='utf-8-sig'):
    # Source files may be archived after an applied import (complementIren/Archives_Iren)
    path = os.path.join(FOLDER, filename)
    if not os.path.exists(path):
        path = os.path.join(FOLDER, 'Archives_Iren', filename)
    with open(path, encoding=encoding, newline='') as f:
        return list(csv.DictReader(f, delimiter=delimiter))

# --------------------------------------------------------------------------- curated data

# Canonical name overrides (source name -> canonical enterprise name)
NAME_OVERRIDES = {
    'Merlin': 'Merlin Labs',
    'DONECLE': 'Donecle',
    'Sony Interactive Entertainment': 'Sony Interactive Entertainment',
    'Bandai Namco Holdings': 'Bandai Namco',
    'Square Enix Holdings': 'Square Enix',
    'Sega Sammy Holdings': 'Sega Sammy',
    'Konami Group': 'Konami',
    'Koei Tecmo Holdings': 'Koei Tecmo',
    'NCSoft (renamed NC in 2026)': 'NCSoft',
    'Roblox Corporation': 'Roblox',
    'Pullup Entertainment (ex Focus Entertainment)': 'Pullup Entertainment',
    'Everplay Group (ex Team17)': 'Everplay Group',
    'Kadokawa Corporation': 'Kadokawa',
    'Strategy Inc. (ex-MicroStrategy)': 'Strategy (ex-MicroStrategy)',
    'Yellowfin (BI Group)': 'Yellowfin',
    'Zoho Analytics (Zoho Corporation)': 'Zoho Corporation',
    'Cloud Software Group (TIBCO Software)': 'Cloud Software Group',
    'IBM (Cognos Analytics)': 'IBM',
    'SAP (SAP Analytics Cloud / BusinessObjects)': 'SAP',
    'Science Corp': 'Science Corporation',
    # robotics batch
    'Yaskawa Electric / Motoman': 'Yaskawa Electric',
    'SIASUN Robot & Automation': 'Siasun Robot & Automation',
    'DAIHEN / OTC': 'DAIHEN',
    # AI data annotation batch (xlsx)
    'HumanSignal (Label Studio)': 'HumanSignal',
    'Explosion (spaCy / Prodigy)': 'Explosion',
}

OWNERSHIP_TO_ORG = {
    'Listed': 'Publicly traded company',
    'Private': 'Private company',
    'Subsidiary': 'Subsidiary',
}

# Video-game publishers: curated numerics (USD millions) and metadata.
# cap = market capitalization (listed) or last reliable valuation (private, noted).
# funds_raised left NULL: source provides IPO narratives, not cumulative totals.
VG = {
    'Sony Interactive Entertainment': dict(cap=None, rev=31000, profit=None, founded=1993, city='San Mateo', country='United States', org='Subsidiary', sectors=['Gaming', 'Hardware', 'Media & Entertainment'], investors='Sony Group'),
    'Nintendo': dict(cap=57000, rev=15400, profit=2800, founded=1889, city='Kyoto', country='Japan', org='Publicly traded company', sectors=['Gaming', 'Hardware', 'Media & Entertainment'], investors='Master Trust Bank of Japan, Custody Bank of Japan, Public Investment Fund'),
    'Electronic Arts': dict(cap=55000, rev=7500, profit=887, founded=1982, city='Redwood City', country='United States', org='Private company', sectors=['Gaming'], investors='Public Investment Fund, Silver Lake, Affinity Partners'),
    'Take-Two Interactive': dict(cap=38000, rev=6660, profit=-298, founded=1993, city='New York City', country='United States', org='Publicly traded company', sectors=['Gaming'], investors='Vanguard, BlackRock, Public Investment Fund, JPMorgan Investment Management, State Street'),
    'Ubisoft': dict(cap=800, rev=1500, profit=-1667, founded=1986, city='Saint-Mande', country='France', org='Publicly traded company', sectors=['Gaming'], investors='Guillemot family, Tencent'),
    'Embracer Group': dict(cap=1800, rev=1700, profit=-554, founded=2011, city='Karlstad', country='Sweden', org='Publicly traded company', sectors=['Gaming'], investors='Lars Wingefors AB, DNB Asset Management, Savvy Games Group, Alecta'),
    'Bandai Namco Holdings': dict(cap=22000, rev=8600, profit=900, founded=2005, city='Tokyo', country='Japan', org='Publicly traded company', sectors=['Gaming', 'Media & Entertainment'], investors='Master Trust Bank of Japan, Custody Bank of Japan, Sony Group, Nintendo'),
    'Square Enix Holdings': dict(cap=5800, rev=1900, profit=189, founded=2003, city='Tokyo', country='Japan', org='Publicly traded company', sectors=['Gaming', 'Media & Entertainment'], investors='Yasuhiro Fukushima, 3D Investment Partners, Master Trust Bank of Japan'),
    'Capcom': dict(cap=11000, rev=1240, profit=348, founded=1979, city='Osaka', country='Japan', org='Publicly traded company', sectors=['Gaming'], investors='Master Trust Bank of Japan, Crossroad Co, Saudi EGDC, Vanguard'),
    'Sega Sammy Holdings': dict(cap=4200, rev=3100, profit=-37, founded=2004, city='Tokyo', country='Japan', org='Publicly traded company', sectors=['Gaming', 'Media & Entertainment'], investors='Hajime Satomi family, Wellington Management, Nomura Asset Management, BlackRock'),
    'Konami Group': dict(cap=19000, rev=3100, profit=637, founded=1969, city='Tokyo', country='Japan', org='Publicly traded company', sectors=['Gaming', 'Media & Entertainment'], investors='Master Trust Bank of Japan, Kozuki Foundation, Kozuki Holding, Custody Bank of Japan'),
    'Koei Tecmo Holdings': dict(cap=3600, rev=563, profit=273, founded=2009, city='Yokohama', country='Japan', org='Publicly traded company', sectors=['Gaming'], investors='Koyu Holdings, Kankyo Kagaku, Vanguard, Nomura Asset Management'),
    'NetEase': dict(cap=76000, rev=16100, profit=4800, founded=1997, city='Hangzhou', country='China', org='Publicly traded company', sectors=['Gaming'], investors='William Lei Ding, BlackRock, Capital Research, Vanguard'),
    'Nexon': dict(cap=12900, rev=3100, profit=600, founded=1994, city='Tokyo', country='Japan', org='Publicly traded company', sectors=['Gaming'], investors='NXC Corp'),
    'Krafton': dict(cap=6500, rev=2300, profit=500, founded=2007, city='Seoul', country='South Korea', org='Publicly traded company', sectors=['Gaming'], investors='Chang Byung-gyu, Tencent, National Pension Service'),
    'NCSoft (renamed NC in 2026)': dict(cap=3500, rev=1060, profit=245, founded=1997, city='Seongnam', country='South Korea', org='Publicly traded company', sectors=['Gaming'], investors='Kim Taek-jin, Public Investment Fund, Netmarble, National Pension Service'),
    'Netmarble': dict(cap=2200, rev=2000, profit=170, founded=2000, city='Seoul', country='South Korea', org='Publicly traded company', sectors=['Gaming'], investors='Bang Jun-hyuk, CJ ENM, NC, Tencent'),
    'Roblox Corporation': dict(cap=32600, rev=4890, profit=-1070, founded=2004, city='San Mateo', country='United States', org='Publicly traded company', sectors=['Gaming', 'Media & Entertainment'], investors='David Baszucki, Altos Ventures, Vanguard, Index Ventures, Fidelity, BlackRock'),
    'Playtika': dict(cap=860, rev=2760, profit=-206, founded=2010, city='Herzliya', country='Israel', org='Publicly traded company', sectors=['Gaming'], investors='Alpha Frontier, On Chau, Robert Antokol'),
    'CD Projekt': dict(cap=6500, rev=235, profit=160, founded=1994, city='Warsaw', country='Poland', org='Publicly traded company', sectors=['Gaming'], investors='Marcin Iwinski, Michal Kicinski, Piotr Nielubowicz, Nationale-Nederlanden PTE'),
    'Paradox Interactive': dict(cap=1600, rev=230, profit=13, founded=1999, city='Stockholm', country='Sweden', org='Publicly traded company', sectors=['Gaming'], investors='WesterInvest, Investment AB Spiltan, Tencent'),
    'Pullup Entertainment (ex Focus Entertainment)': dict(cap=73, rev=330, profit=-15, founded=1995, city='Paris', country='France', org='Publicly traded company', sectors=['Gaming'], investors='Neology Holding'),
    'Nacon': dict(cap=9, rev=188, profit=-428, founded=2019, city='Lesquin', country='France', org='Publicly traded company', sectors=['Gaming', 'Hardware'], investors='Bigben Interactive'),
    'Everplay Group (ex Team17)': dict(cap=850, rev=222, profit=36, founded=1990, city='Wakefield', country='United Kingdom', org='Publicly traded company', sectors=['Gaming'], investors='Debbie Bestwick, Gresham House, Octopus Investments, Fidelity International'),
    'Devolver Digital': dict(cap=100, rev=108, profit=-16, founded=2009, city='Austin', country='United States', org='Private company', sectors=['Gaming'], investors='Harry Miller, NetEase, Graeme Struthers, Nigel Lowrie, Sony Interactive Entertainment'),
    'Kadokawa Corporation': dict(cap=3700, rev=1900, profit=9, founded=1945, city='Tokyo', country='Japan', org='Publicly traded company', sectors=['Gaming', 'Media & Entertainment'], investors='Sony Group, Oasis Management, Tencent, Master Trust Bank of Japan'),
    'Perfect World': dict(cap=2950, rev=940, profit=103, founded=2004, city='Beijing', country='China', org='Publicly traded company', sectors=['Gaming', 'Media & Entertainment'], investors='Perfect World Holding Group, Kuaile Yongjiu Equity Investment'),
    '37 Interactive Entertainment': dict(cap=5450, rev=2250, profit=408, founded=2011, city='Guangzhou', country='China', org='Publicly traded company', sectors=['Gaming'], investors='Li Weiwei, Zeng Kaitian, Hu Yuhang'),
    'Pearl Abyss': dict(cap=1400, rev=260, profit=-6, founded=2010, city='Gwacheon', country='South Korea', org='Publicly traded company', sectors=['Gaming'], investors='Kim Dae-il, Seo Yong-su'),
    'Kakao Games': dict(cap=750, rev=330, profit=-102, founded=2016, city='Seongnam', country='South Korea', org='Publicly traded company', sectors=['Gaming'], investors='LY Corporation, Kakao'),
    'Supercell': dict(cap=10200, rev=3000, profit=None, founded=2010, city='Helsinki', country='Finland', org='Private company', sectors=['Gaming'], investors='Tencent'),
    'Shift Up': dict(cap=1440, rev=220, profit=143, founded=2013, city='Seoul', country='South Korea', org='Publicly traded company', sectors=['Gaming'], investors='Kim Hyung-tae, Tencent, National Pension Service'),
    'Stillfront Group': dict(cap=207, rev=570, profit=-239, founded=2010, city='Stockholm', country='Sweden', org='Publicly traded company', sectors=['Gaming'], investors='Knuth Capital, Laureus Capital, Fidelity International, DNB Asset Management'),
    'XD Inc': dict(cap=2400, rev=859, profit=230, founded=2003, city='Shanghai', country='China', org='Publicly traded company', sectors=['Gaming'], investors='Huang Yimeng, Dai Yunjie, Vanguard'),
    'DeNA': dict(cap=1510, rev=934, profit=120, founded=1999, city='Tokyo', country='Japan', org='Publicly traded company', sectors=['Gaming', 'Media & Entertainment', 'HealthTech'], investors='Tomoko Namba, Nintendo, Master Trust Bank of Japan'),
    'Century Huatong': dict(cap=15000, rev=5650, profit=837, founded=2005, city='Shanghai', country='China', org='Publicly traded company', sectors=['Gaming', 'Cloud Provider'], investors='Wang Ji, Linzhi Tencent Technology'),
}

# BI vendors: fully curated English records (translated from the French source).
BI = {
    'Qlik': dict(cap=10000, funds=None, rev=800, profit=None, founded=1993, city='King of Prussia', country='United States', org='Private company', status='Active', sectors=['Data', 'SaaS'],
        investors='Thoma Bravo, Abu Dhabi Investment Authority', competitors='Microsoft Power BI, Tableau, MicroStrategy, ThoughtSpot, SAP Analytics Cloud', partners='AWS, Microsoft Azure, Snowflake, Databricks, Google Cloud', website=None,
        desc="Qlik is a data analytics and integration platform vendor founded in Lund, Sweden in 1993 as QlikTech, a pioneer of associative in-memory analytics with QlikView. Acquired by Thoma Bravo for about USD 3 billion in 2016 and delisted, it bought Talend for about USD 2.4 billion in 2023; ADIA took a minority stake in a deal valuing the company around USD 10 billion (closed May 2025). Its Qlik Sense and Qlik Cloud products combine self-service BI, data integration and generative AI, sold through SaaS subscriptions and legacy perpetual licences."),
    'Strategy Inc. (ex-MicroStrategy)': dict(cap=59000, funds=None, rev=477, profit=-4200, founded=1989, city='Tysons Corner', country='United States', org='Publicly traded company', status='Active', sectors=['Data', 'SaaS', 'Blockchain & Web3'],
        investors='Public shareholders (Nasdaq: MSTR)', competitors='SAP Analytics Cloud, Oracle Analytics, Qlik, Domo, IBM Cognos', partners='AWS, Microsoft Azure, Snowflake', website=None,
        desc="Strategy (formerly MicroStrategy), founded in 1989 by Michael Saylor, pioneered relational OLAP business intelligence in the 1990s and has been listed on Nasdaq since 1998. Since 2020 it has massively invested its treasury in bitcoin, becoming the largest corporate BTC holder (713,502 BTC as of February 2026) and renaming itself Strategy in 2025; it raised USD 25.3 billion in 2025 through equity and convertibles to buy bitcoin. Its Strategy One / HyperIntelligence enterprise analytics software generated USD 477 million in 2025, while the group booked a net loss of about USD 4.2 billion on bitcoin value declines."),
    'Alteryx': dict(cap=4400, funds=None, rev=970, profit=-179, founded=1997, city='Irvine', country='United States', org='Private company', status='Active', sectors=['Data', 'SaaS'],
        investors='Clearlake Capital Group, Insight Partners', competitors='Tableau Prep, Microsoft Power Query, Talend, KNIME', partners='Snowflake, Databricks, Microsoft, AWS', website=None,
        desc="Alteryx is a low-code/no-code data preparation and analytics platform (Alteryx Designer, Analytics Cloud) founded in 1997 (originally SRC LLC) that lets business analysts clean, blend and automate data workflows without programming. Listed in 2017, it was taken private in 2024 by Clearlake Capital and Insight Partners for about USD 4.4 billion. It reported USD 970 million revenue and a USD 179 million net loss in 2023, its last published fiscal year before delisting."),
    'Domo': dict(cap=167, funds=700, rev=318.9, profit=-59.3, founded=2010, city='American Fork', country='United States', org='Publicly traded company', status='Active', sectors=['Data', 'SaaS'],
        investors='SoftBank, Morgan Stanley Investment Management, T. Rowe Price, BlackRock', competitors='Tableau, Power BI, Qlik, Sisense, Grow.com', partners='Snowflake, Amazon Redshift, Workday, Salesforce', website=None,
        desc="Domo is a cloud BI platform founded in 2010 by Josh James (co-founder of Omniture) that connects hundreds of data sources to dashboards and management apps with a strong focus on executive ease of use. After raising about USD 700 million pre-IPO and listing on Nasdaq in 2018, its assets and employees were acquired by Progress Software for USD 400 million (announced July 2026, closed September 2026). It reported USD 318.9 million revenue and a USD 59.3 million net loss for the fiscal year ended January 2026."),
    'Sisense': dict(cap=1100, funds=275, rev=185, profit=None, founded=2004, city='New York', country='United States', org='Private company', status='Active', sectors=['Data', 'SaaS'],
        investors='Insight Partners, Bessemer Venture Partners, Battery Ventures, DFJ Growth, Opus Capital', competitors='Looker, ThoughtSpot, GoodData, AWS QuickSight, Domo', partners='Snowflake, Google Cloud, AWS, Databricks', website=None,
        desc="Sisense is an embedded analytics platform founded in Tel Aviv in 2004, originally built around its proprietary in-chip ElastiCube analytics engine before pivoting to infused analytics embedded in third-party applications. It lets software vendors and enterprises integrate dashboards and AI insights directly into their products, sold as usage-based SaaS mostly white-labelled to software editors (B2B2B). It has raised about USD 275 million, including a USD 100 million Series F in January 2020 at a valuation above USD 1 billion, with an estimated ARR of about USD 185 million in 2024."),
    'ThoughtSpot': dict(cap=4400, funds=674, rev=150, profit=None, founded=2012, city='Sunnyvale', country='United States', org='Private company', status='Active', sectors=['Data', 'SaaS', 'Natural Language Processing'],
        investors='Lightspeed Venture Partners, Khosla Ventures, Silver Lake Waterman, Sapphire Ventures, Geodesic Capital', competitors='Sigma Computing, Power BI, Tableau, Looker, Domo', partners='Snowflake, Databricks, AWS, Google Cloud', website=None,
        desc="ThoughtSpot is an agentic, conversational analytics platform founded in 2012 by former Google and Nutanix engineers, known for applying natural-language search to enterprise data and for its Spotter AI analyst. It acquired Mode Analytics in 2023 to strengthen SQL/notebook analysis. The company has raised about USD 674 million, was valued around USD 4.4 billion at its July 2023 Series F extension, and reported roughly USD 150 million ARR in 2023 with SaaS revenue growing more than 40% in 2024."),
    'Board International': dict(cap=None, funds=None, rev=150, profit=None, founded=1994, city='Chiasso', country='Switzerland', org='Private company', status='Active', sectors=['Data', 'SaaS'],
        investors='Nordic Capital', competitors='SAP Analytics Cloud, Anaplan, Oracle EPM, Tagetik', partners='Microsoft Azure', website=None,
        desc="Board International, founded in 1994 in Chiasso, Switzerland, provides a unified decision-making platform combining business intelligence, budgeting and planning (EPM/CPM), predictive analytics and simulation for finance and operations teams. Historically profitable and privately held, it has been majority-controlled by Nordic Capital since 2019. Licences and SaaS subscriptions are sold mainly through a partner and integrator network to mid-market and large accounts, with revenue estimated around USD 150 million."),
    'Yellowfin (BI Group)': dict(cap=None, funds=None, rev=None, profit=None, founded=2003, city='Melbourne', country='Australia', org='Subsidiary', status='Acquired', end_year=2022, end_reason='Acquisition', sectors=['Data', 'SaaS'],
        investors='Idera Inc., TA Associates, HGGC', competitors='Sisense, GoodData, Logi Analytics, Qrvey', partners='AWS, Microsoft Azure', website=None,
        desc="Yellowfin is an embedded and automated business intelligence vendor founded in Melbourne in 2003, known for automated anomaly and trend detection (Signals) aimed at software vendors embedding analytics in their products. It was acquired in January 2022 by Idera Inc., which grouped it with Izenda in a dedicated BI Group unit. Revenue comes from OEM/embedded licences and SaaS subscriptions billed to partner software editors."),
    'Pyramid Analytics': dict(cap=1000, funds=175, rev=None, profit=None, founded=2009, city='Amsterdam', country='Netherlands', org='Private company', status='Active', sectors=['Data', 'SaaS'],
        investors='General Oriental Investments, H.I.G. Growth Partners, Jerusalem Venture Partners, Viola, Sequoia Capital', competitors='ThoughtSpot, Power BI, Tableau, Qlik, Domo', partners='Microsoft, Snowflake', website=None,
        desc="Pyramid Analytics, founded in 2009 in Amsterdam by Omri Kohl, Avi Perez and Herbert Ochtman, provides a unified decision-intelligence platform integrating self-service BI, data science and generative AI (Pyramid AI) within a centrally governed environment. It has raised about USD 175 million, including a USD 120 million Series E in May 2022 co-led by General Oriental Investments and H.I.G. Growth Partners at a valuation close to USD 1 billion. It sells SaaS subscriptions per user or capacity, directly and through technology partners such as Microsoft."),
    'GoodData': dict(cap=None, funds=117, rev=63, profit=None, founded=2007, city='San Francisco', country='United States', org='Private company', status='Active', sectors=['Data', 'SaaS'],
        investors='General Catalyst, Fidelity Growth Partners, Tenaya Capital', competitors='Sisense, Yellowfin, Logi Analytics, Cumul.io', partners='AWS, Snowflake, Databricks, BigQuery', website=None,
        desc="GoodData, founded in 2007, was one of the first cloud-native BI platforms and has refocused since 2020 on headless, API-first embedded analytics (GoodData.CN) aimed at developers. Its platform lets SaaS vendors embed customisable, multi-tenant dashboards into their applications, monetised through consumption-based SaaS subscriptions plus a self-hosted open-source offering. The company has raised about USD 117 million since 2007, with revenue estimated around USD 63 million in 2024."),
    'Sigma Computing': dict(cap=3000, funds=640, rev=200, profit=None, founded=2014, city='San Francisco', country='United States', org='Private company', status='Active', sectors=['Data', 'SaaS'],
        investors='Princeville Capital, Altimeter, Avenir Growth, D1 Capital Partners, Spark Capital, Sutter Hill Ventures, Snowflake Ventures, Databricks Ventures', competitors='ThoughtSpot, Looker, Power BI, Hex, Tableau', partners='Snowflake, Databricks, AWS', website=None,
        desc="Sigma Computing, founded in 2014 by Jason Frantz and Rob Woollen, is a cloud-native BI platform with a spreadsheet-like interface that lets non-technical users join and analyse large volumes of data directly in cloud data warehouses such as Snowflake and Databricks, without extracts. It raised about USD 640 million including a USD 80 million Series E in May 2026 at a valuation around USD 3 billion. ARR reached about USD 200 million in April 2026, doubling in one year."),
    'Hex': dict(cap=None, funds=177, rev=None, profit=None, founded=2019, city='San Francisco', country='United States', org='Private company', status='Active', sectors=['Data', 'SaaS'],
        investors='Avra, Sequoia Capital, Redpoint Ventures, Andreessen Horowitz, Amplify Partners, Snowflake Ventures, Databricks Ventures', competitors='Mode Analytics, Deepnote, Sigma Computing, Observable', partners='Snowflake, Databricks, dbt Labs', website=None,
        desc="Hex is a collaborative, agentic workspace for data science and analytics founded in 2019 by Palantir alumni Barry McCardel, Caitlin Colgrove and Glen Takahashi, combining notebooks (SQL, Python, no-code), generative AI and shareable data apps. It acquired BI startup Hashboard in April 2025 to extend into visualisation. The company has raised about USD 177 million in total, including a USD 70 million Series C in May 2025 led by Avra, and sells freemium SaaS subscriptions with paid per-seat tiers."),
    'AtScale': dict(cap=None, funds=95, rev=None, profit=None, founded=2013, city='San Mateo', country='United States', org='Private company', status='Active', sectors=['Data', 'SaaS'],
        investors='Snowflake Ventures, Morgan Stanley, Atlantic Bridge, Comcast Ventures, Wells Fargo, Storm Ventures, UMC Capital', competitors='dbt Semantic Layer, Cube.dev, Looker', partners='Snowflake, Microsoft Power BI, Tableau, Databricks', website=None,
        desc="AtScale, founded in 2013, develops a universal semantic layer that keeps business metrics and dimensions consistent across cloud data warehouses and existing BI tools such as Power BI, Tableau and Excel. It has disclosed about USD 95 million of funding from seed to Series D (2013-2018), plus an investment from Snowflake Ventures in December 2025 described as its largest to date. The enterprise SaaS subscription is sold as a complement to customers' existing BI stack."),
    'Kyligence': dict(cap=None, funds=118, rev=None, profit=None, founded=2016, city='Shanghai', country='China', org='Private company', status='Active', sectors=['Data', 'SaaS'],
        investors='SPDB International, Redpoint Ventures, Sequoia Capital China, Shunwei Capital', competitors='Apache Kylin, Kyvos Insights, AtScale', partners='Snowflake, Databricks, Microsoft Azure', website=None,
        desc="Kyligence was founded in 2016 by the creators of the open-source Apache Kylin OLAP-on-Hadoop project to commercialise large-scale multidimensional analytics for finance and industry. Its platform provides OLAP analytics and an automated metrics layer (Kyligence Zen/Copilot) for very large financial and operational datasets, sold through SaaS subscriptions and data-volume licences with a strong presence in China and the United States. It has raised about USD 118 million, including a USD 70 million Series D in April 2021 led by SPDB International."),
    'Incorta': dict(cap=None, funds=195, rev=29, profit=None, founded=2013, city='San Mateo', country='United States', org='Private company', status='Active', sectors=['Data', 'SaaS'],
        investors='Prysm Capital, GV, Kleiner Perkins, M12, Sorenson Capital, Telstra Ventures, National Grid Ventures', competitors='SAP Analytics Cloud, Oracle Analytics, Qlik, Board International', partners='AWS, Microsoft Azure, SAP, Oracle', website=None,
        desc="Incorta, founded in 2013 by former Oracle executives, provides a unified analytics platform that aggregates and analyses complex ERP data (notably SAP and Oracle) in near real time without traditional ETL or costly upfront modelling. It targets large industrial accounts with enterprise SaaS subscriptions priced by data volume and users. The company has raised about USD 195 million, including a USD 120 million Series D in June 2021 led by Prysm Capital, with ARR estimated around USD 29 million in 2024."),
    'Cloud Software Group (TIBCO Software)': dict(cap=None, funds=None, rev=None, profit=None, founded=1997, city='Palo Alto', country='United States', org='Private company', status='Active', sectors=['Data', 'SaaS', 'ICT'],
        investors='Vista Equity Partners, Evergreen Coast Capital', competitors='SAS Institute, MathWorks, Seeq, AVEVA', partners='AWS, Microsoft Azure, Snowflake', website=None,
        desc="Cloud Software Group combines TIBCO Software, founded in 1997 and acquired by Vista Equity Partners in 2014 for about USD 4.3 billion, with Citrix following their 2022 merger valued around USD 16.5 billion. Its Spotfire and Jaspersoft products remain references in industrial and scientific analytics and visualisation, combined with real-time integration and event-processing tools. The group, owned by Vista and Elliott's Evergreen Coast Capital, announced the acquisition of Arctera (over USD 400 million revenue) in 2025, selling mainly to large industrial, pharma and energy accounts as licences transition to SaaS."),
    'insightsoftware': dict(cap=4000, funds=None, rev=350, profit=43, founded=2010, city='Raleigh', country='United States', org='Private company', status='Active', sectors=['Data', 'SaaS', 'Financial Services'],
        investors='TA Associates, Hg, Genstar Capital', competitors='Board International, Anaplan, GoodData, Yellowfin', partners='Microsoft, SAP, Oracle', website=None,
        desc="insightsoftware, founded in 2010 and based in Raleigh, North Carolina, has built an integrated financial reporting, planning (EPM) and embedded analytics suite (Logi Symphony) through more than 25 acquisitions since 2018, including Logi Analytics, Izenda and Jedox. Controlled by successive private equity funds (TA Associates, Hg since 2021 at about USD 4 billion enterprise value, Genstar), it targets CFO organisations and software vendors through SaaS subscriptions and white-label licences. Revenue is around USD 350 million with reported profit of USD 43 million in 2024."),
    'Phocas Software': dict(cap=None, funds=45, rev=40, profit=None, founded=2001, city='Sydney', country='Australia', org='Private company', status='Active', sectors=['Data', 'SaaS'],
        investors='Ellerston Capital, OneVentures', competitors='Domo, Board International, Yellowfin, Sage Intacct Analytics', partners='Epicor, Sage, Infor', website=None,
        desc="Phocas Software, founded in Australia in 2001, specialises in turnkey business intelligence for mid-market distribution, manufacturing and wholesale companies, combining financial reporting, sales and inventory analytics. Self-funded and profitable for its first twenty years, it raised USD 45 million in January 2021 from Ellerston Capital and OneVentures to accelerate expansion in the UK and North America. It sells per-user SaaS subscriptions directly and through ERP resellers, with declared revenue around USD 40 million in 2021."),
    'Grow.com': dict(cap=None, funds=26, rev=None, profit=None, founded=2014, city='Lehi', country='United States', org='Subsidiary', status='Acquired', end_year=2022, end_reason='Acquisition', sectors=['Data', 'SaaS'],
        investors='Epicor, Toba Capital, Peterson Ventures, Pelion Venture Partners, Kickstart Seed Fund, HubSpot', competitors='Databox, Klipfolio, Domo, Zoho Analytics', partners='QuickBooks, HubSpot, Salesforce, Google Ads', website=None,
        desc="Grow.com, founded in 2014 in Utah's Silicon Slopes, offers a turnkey BI platform for small and mid-sized businesses with preconfigured dashboards and ready-made connectors to common SaaS tools (CRM, accounting, marketing), promising fast deployment without a dedicated data team. It raised about USD 26 million, including a USD 16 million Series B in February 2018 led by Toba Capital, before being acquired by ERP vendor Epicor in March 2022."),
    'Databox': dict(cap=None, funds=13, rev=20.5, profit=None, founded=2015, city='Boston', country='United States', org='Private company', status='Active', sectors=['Data', 'SaaS', 'Marketing'],
        investors='Runa Capital, Point Nine Capital, Uncork Capital', competitors='Grow.com, Klipfolio, Geckoboard, AgencyAnalytics', partners='HubSpot, Google Analytics, Facebook Ads, Salesforce', website=None,
        desc="Databox, founded in 2015 in Boston, focuses on automated marketing and sales dashboards for SMBs and agencies, with hundreds of ready-made integrations, automated alerts and an emphasis on simplicity. It is sold as tiered freemium SaaS subscriptions targeting marketing teams and agencies. The company has raised about USD 13 million in total, with ARR estimated around USD 20.5 million in 2024."),
    'Klipfolio': dict(cap=None, funds=19.4, rev=14, profit=None, founded=2001, city='Ottawa', country='Canada', org='Private company', status='Active', sectors=['Data', 'SaaS'],
        investors='OMERS Ventures', competitors='Databox, Grow.com, Geckoboard, Google Looker Studio', partners='Google Analytics, HubSpot, Salesforce, QuickBooks', website=None,
        desc="Klipfolio, founded in Ottawa in 2001, was one of the pioneers of cloud dashboards for small and mid-sized businesses and has recently refocused on PowerMetrics, a lighter metrics-centric offering. Its platform provides real-time dashboards and metrics with an extensive library of connectors and preconfigured templates, sold as tiered SaaS subscriptions. The company has raised about USD 19.4 million in total (USD 6.2 million Series A in 2015, CAD 12 million Series B in 2017), with revenue estimated around USD 14 million in 2024."),
    'Zoho Analytics (Zoho Corporation)': dict(cap=None, funds=0, rev=1400, profit=370, founded=1996, city='Chennai', country='India', org='Private company', status='Active', sectors=['Data', 'SaaS', 'Workflow & Productivity'],
        investors='Founders and employees (fully bootstrapped)', competitors='Domo, Grow.com, Power BI, Google Looker Studio', partners='Zoho ecosystem (CRM, Books, People)', website=None,
        desc="Zoho Corporation, founded in 1996 as AdventNet and led by Sridhar Vembu, is a fully private, bootstrapped software group whose Zoho Analytics module is one of about 55 applications in its integrated suite. Zoho Analytics provides self-service BI embedded in the Zoho suite (CRM, finance, HR), making it easy to combine data from Zoho apps and third-party sources, sold per user or data rows, standalone or bundled, with aggressive pricing. The group reported revenue of about USD 1.4 billion and profit of about USD 370 million for fiscal year 2024-25, with no external funding ever raised."),
    'Metabase': dict(cap=None, funds=42.5, rev=None, profit=None, founded=2014, city='San Francisco', country='United States', org='Private company', status='Active', sectors=['Data', 'SaaS', 'Developer Tools'],
        investors='Insight Partners, NEA, Expa', competitors='Preset, Redash, Looker Studio', partners='PostgreSQL, Snowflake, BigQuery, dbt Labs', website=None,
        desc="Metabase, created at the end of 2014 by Sameer Al-Sakran within the startup studio Expa before becoming independent, is an open-source BI tool enabling visual queries without SQL and easy dashboard sharing. It grew through broad developer adoption of its open-source core, monetised via an open-core model with a managed cloud service (Metabase Cloud) and a paid Enterprise edition (SSO, governance). It has raised about USD 42.5 million (USD 8 million Series A in 2019, USD 30 million Series B in 2021)."),
    'Preset': dict(cap=144, funds=48.4, rev=2.8, profit=None, founded=2019, city='San Francisco', country='United States', org='Private company', status='Active', sectors=['Data', 'SaaS', 'Developer Tools'],
        investors='Redpoint Ventures, Andreessen Horowitz', competitors='Metabase, Redash, Looker Studio, Hex', partners='Snowflake, BigQuery, dbt Labs, Databricks', website=None,
        desc="Preset, founded in 2019 by Maxime Beauchemin, the creator of Apache Superset and Apache Airflow at Airbnb, commercialises a managed cloud version of the open-source Apache Superset data visualisation project. Its open-core model keeps Superset free while Preset Cloud provides managed hosting, security and enterprise features via SaaS subscriptions. The company has raised about USD 48.4 million, including a USD 35.9 million Series B in August 2021, with revenue estimated around USD 2.8 million in 2024."),
    'Toucan Toco': dict(cap=None, funds=13.6, rev=6.7, profit=-3.2, founded=2014, city='Paris', country='France', org='Private company', status='Active', sectors=['Data', 'SaaS'],
        investors='Balderton Capital, ISAI Cap Venture', competitors='Power BI, Qlik, Dataiku', partners='Capgemini, Snowflake, Google Cloud', website=None,
        desc="Toucan Toco, founded in Paris in 2014, specialises in data storytelling: a narrative BI platform for building simple, engaging analytics applications for non-technical business users, with strong traction among large French groups and gradual international expansion. It sells SaaS subscriptions per application or user, directly to large accounts and through integrator partnerships, notably with Capgemini. After five bootstrapped years it raised EUR 12 million in 2019 (EUR 8 million equity and EUR 4 million debt), reported EUR 5.95 million revenue in 2020 and declared break-even in 2022."),
    'Datapine': dict(cap=None, funds=None, rev=None, profit=None, founded=2012, city='Berlin', country='Germany', org='Subsidiary', status='Acquired', end_year=None, end_reason='Acquisition', sectors=['Data', 'SaaS'],
        investors='RIB Software', competitors='Klipfolio, Databox, Zoho Analytics, Grow.com', partners='Google Analytics, Salesforce, HubSpot', website=None,
        desc="Datapine, founded in Berlin in 2012, targeted European SMBs and mid-caps with a simplified self-service BI offering focused on KPIs, preconfigured dashboards by business function and AI-based automated alerts. Largely self-funded, it was absorbed by RIB Software (part of the Schneider Electric group) and its product is now marketed as RIB BI+. It historically sold tiered SaaS subscriptions priced by users and data sources."),
    # Existing entities enriched with BI-row data (fill-missing only; justified
    # replacements are listed in REPLACEMENTS)
    'Amplitude': dict(cap=None, funds=None, rev=None, profit=None, founded=2012, city=None, country=None, org=None, status=None, sectors=None,
        investors='Battery Ventures, IVP, Sapphire Ventures, Benchmark', competitors='Mixpanel, Heap, Google Analytics, Pendo', partners='Snowflake, Segment, AWS', website=None,
        desc="Amplitude, founded in 2012 in San Francisco, is a leading digital product analytics platform that helps product and growth teams understand application usage and optimise engagement. It went public on Nasdaq through a direct listing in 2021 after raising about USD 336 million in venture capital. Revenue reached USD 343.2 million in 2025 (+15%) with a net loss of USD 88.5 million, under a volume-based SaaS model with a free entry tier."),
    'Mixpanel': dict(cap=1000, funds=277, rev=210, profit=None, founded=2009, city='San Francisco', country='United States', org='Private company', status='Active', sectors=None,
        investors='Bain Capital Tech Opportunities, Andreessen Horowitz, Sequoia Capital, Y Combinator', competitors='Amplitude, Heap, Google Analytics, PostHog', partners='Segment, Snowflake, Google BigQuery', website=None,
        desc="Mixpanel, founded in 2009, was one of the first event-based product analytics tools for mobile and web applications and has remained private through several growth and repositioning cycles. Its platform tracks user journeys, retention and conversion with growing AI-assisted analysis features, sold as volume-based SaaS subscriptions with a free entry tier. It has raised about USD 277 million, was valued around USD 1 billion at its November 2021 Series C, and had an estimated ARR of about USD 210 million in 2025; it acquired DoubleLoop in October 2025 and named Jen Taylor CEO in September 2025."),
    'IBM (Cognos Analytics)': dict(cap=None, funds=None, rev=None, profit=10600, founded=None, city=None, country=None, org=None, status=None, sectors=None,
        investors=None, competitors=None, partners=None, website=None,
        desc="IBM, founded in 1911, built its BI presence through the 2008 acquisition of Cognos for about USD 5 billion; Cognos Analytics remains a pillar of its decision-support offering, now enriched with watsonx AI."),
    'SAP (SAP Analytics Cloud / BusinessObjects)': dict(cap=243000, funds=None, rev=41600, profit=8250, founded=1972, city='Walldorf', country='Germany', org='Publicly traded company', status='Active', sectors=None,
        investors='Public shareholders (Xetra/NYSE: SAP)', competitors='Oracle Analytics, IBM Cognos, Microsoft Power BI, Board International', partners='Microsoft, AWS, Google Cloud, Databricks', website=None,
        desc="SAP SE, founded in 1972 by former IBM engineers, built its analytics offering through the 2007 acquisition of Business Objects (about USD 6.8 billion) and the development of SAP Analytics Cloud, integrated with its S/4HANA ERP suite and the Joule generative AI assistant. Group revenue was EUR 36.8 billion in 2025 (of which EUR 21.0 billion cloud) with IFRS profit after tax of EUR 7.3 billion."),
    'Dataiku': dict(cap=None, funds=None, rev=None, profit=None, founded=2013, city='New York', country=None, org=None, status=None, sectors=None,
        investors='Tiger Global, ICONIQ, Wellington Management, Stripes, Battery Ventures, CapitalG, Serena Capital, Alven', competitors='Databricks, Alteryx, KNIME, DataRobot, Domino Data Lab', partners='Snowflake, Databricks, AWS, Microsoft Azure, NVIDIA', website=None,
        desc="Dataiku, founded in Paris in 2013 by Florian Douetteau and co-founders, is a collaborative data science, machine learning and generative AI platform (Everyday AI) with its operational headquarters now in New York."),
    'Celonis': dict(cap=None, funds=None, rev=None, profit=None, founded=None, city=None, country=None, org=None, status=None, sectors=None,
        investors='Accel, 83North, Durable Capital Partners, Qatar Investment Authority, SoftBank Vision Fund 2, Arena Holdings', competitors='SAP Signavio, UiPath Process Mining, Microsoft Process Mining, ABBYY', partners='SAP, Microsoft, Snowflake, EY, Accenture, Deloitte', website=None,
        desc="Celonis, founded in Munich in 2011, created and leads the process mining category, reconstructing and analysing real business processes from digital traces in IT systems."),
}

# AI x neuroscience / psychology batch (companies_ai_neuroscience_psychology.csv):
# the CSV already provides clean English text and numeric USD millions, so only
# controlled sector labels and the organization type are curated here.
# sectors=None keeps the existing record's sector (matched entities).
NEURO = {
    'Neuralink': dict(sectors=['MedTech', 'Hardware', 'Robotics'], org='Private company'),
    'Synchron': dict(sectors=['MedTech', 'Hardware'], org='Private company'),
    'Precision Neuroscience': dict(sectors=['MedTech', 'Hardware'], org='Private company'),
    'Paradromics': dict(sectors=['MedTech', 'Hardware'], org='Private company'),
    'Blackrock Neurotech': dict(sectors=['MedTech', 'Hardware'], org='Private company'),
    'Kernel': dict(sectors=['MedTech', 'Hardware'], org='Private company'),
    'Science Corp': dict(sectors=['MedTech', 'Hardware', 'Biotech'], org='Private company'),
    'Emotiv': dict(sectors=['MedTech', 'Hardware', 'SaaS'], org='Private company'),
    'Neurable': dict(sectors=['Hardware', 'HealthTech'], org='Private company'),
    'Inbrain Neuroelectronics': dict(sectors=['MedTech', 'Hardware'], org='Private company'),
    'Bitbrain': dict(sectors=['MedTech', 'Hardware'], org='Private company'),
    'Cognixion': dict(sectors=['MedTech', 'Hardware', 'Spatial Computing'], org='Private company'),
    'Alto Neuroscience': dict(sectors=['Biotech', 'HealthTech', 'AI model'], org='Publicly traded company'),
    'Beacon Biosignals': dict(sectors=['HealthTech', 'SaaS', 'AI model'], org='Private company'),
    'Cumulus Neuroscience': dict(sectors=['HealthTech', 'MedTech'], org='Private company'),
    'Linus Health': dict(sectors=['HealthTech', 'SaaS'], org='Private company'),
    'Rune Labs': dict(sectors=['HealthTech', 'SaaS'], org='Private company'),
    'Cognetivity Neurosciences': dict(sectors=['HealthTech', 'SaaS'], org='Private company'),
    'ViewMind': dict(sectors=['HealthTech', 'Computer Vision', 'SaaS'], org='Private company'),
    'NeuroPace': dict(sectors=['MedTech', 'Hardware'], org='Publicly traded company'),
    'Brainomix': dict(sectors=['HealthTech', 'Computer Vision', 'SaaS'], org='Private company'),
    'Holmusk': dict(sectors=['HealthTech', 'Data', 'SaaS'], org='Private company'),
    'Woebot Health': dict(sectors=['HealthTech', 'Natural Language Processing', 'SaaS'], org='Private company'),
    'Wysa': dict(sectors=['HealthTech', 'Natural Language Processing', 'SaaS'], org='Private company'),
    'Limbic': dict(sectors=['HealthTech', 'Natural Language Processing', 'SaaS'], org='Private company'),
    'Eleos Health': dict(sectors=['HealthTech', 'Natural Language Processing', 'SaaS'], org='Private company'),
    'Akili Interactive': dict(sectors=['HealthTech', 'Gaming'], org='Private company'),
    'Big Health': dict(sectors=['HealthTech', 'SaaS'], org='Private company'),
    'Click Therapeutics': dict(sectors=['HealthTech', 'SaaS', 'Biotech'], org='Private company'),
    'Spring Health': dict(sectors=['HealthTech', 'SaaS'], org='Private company'),
    'Lyra Health': dict(sectors=['HealthTech', 'SaaS'], org='Private company'),
    'Talkspace': dict(sectors=['HealthTech', 'SaaS'], org='Publicly traded company'),
    'Headspace': dict(sectors=['HealthTech', 'SaaS'], org='Private company'),
    'Kintsugi': dict(sectors=['HealthTech', 'Voice & Audio AI', 'SaaS'], org='Private company'),
    'Sonde Health': dict(sectors=['HealthTech', 'Voice & Audio AI', 'SaaS'], org='Private company'),
    'Ellipsis Health': dict(sectors=None, org=None),
    'Canary Speech': dict(sectors=['HealthTech', 'Voice & Audio AI', 'SaaS'], org='Private company'),
    'Aitia': dict(sectors=['HealthTech', 'Biotech', 'Digital Twins'], org='Private company'),
    'Cambridge Cognition': dict(sectors=['HealthTech', 'SaaS'], org='Private company'),
}

# GEO/AI-search marketing batch: sectors derived from the source's apriori_segment.
GEO_SEGMENT_SECTORS = {
    'service agency': ['Marketing', 'Professional Services'],
    'pure GEO player': ['Marketing', 'SaaS'],
    'established platform': ['Marketing', 'SaaS'],
    'undetermined': ['Marketing', 'SaaS'],
}
GEO_PUBLIC = {'Yext', 'Similarweb', 'Semrush'}  # listed per source financials

# Photonics/interconnect batch: all listed players; sector by activity group.
PHO_EQUIPMENT = {'Keysight Technologies', 'Teradyne', 'FormFactor', 'Aehr Test Systems', 'AIXTRON', 'Riber', 'Veeco Instruments', 'Oxford Instruments', 'BE Semiconductor Industries'}
PHO_FOUNDRY = {'GlobalFoundries', 'Tower Semiconductor', 'UMC', 'X-FAB', 'Soitec', 'IQE', 'AXT'}
PHO_OPTICS = {'Zhongji Innolight', 'Eoptolink', 'Applied Optoelectronics', 'Accelink Technologies', 'Coherent', 'Lumentum', 'POET Technologies', 'Sivers Semiconductors', 'Fabrinet', 'Fujikura', 'Furukawa Electric', 'Sumitomo Electric'}

# Robotics batch. corrected file is authoritative; overrides below fix
# group-level figures wrongly attached to division records (cap/revenue set to
# the division figure from Robotic_Arms_Key_Players.csv, or None when only the
# parent group figure exists) and organisation types.
ROB_FIX = {
    'ABB Robotics': dict(cap=None, rev=2300, profit=None, org='Subsidiary'),
    'KUKA': dict(org='Subsidiary'),  # Midea-owned, delisted
    'Kawasaki Robotics': dict(cap=None, rev=620, profit=None, org='Subsidiary'),
    'Mitsubishi Electric FA': dict(cap=None, rev=5300, profit=None, org='Subsidiary'),
    'DENSO WAVE': dict(profit=None, org='Subsidiary'),  # profit column held DENSO group net income
    'Epson Robots': dict(cap=None, rev=1370, profit=None, org='Subsidiary'),
    'OMRON Robotics': dict(cap=None, rev=None, profit=None, org='Subsidiary'),
    'Yamaha Motor Robotics': dict(cap=None, rev=None, profit=None, org='Subsidiary'),
    'Universal Robots': dict(profit=None, org='Subsidiary'),  # profit column (554 > revenue 293) implausible
    'Comau': dict(org='Private company'),
    'Stäubli Robotics': dict(org='Private company'),
    'IAI Corporation': dict(org='Private company'),
    'Sepro Group': dict(org='Private company'),
    'WITTMANN Group': dict(org='Private company'),
}

# arms rows equivalent to a corrected row (deduplicated; corrected wins)
ROB_ARMS_EQUIV = {
    'Yaskawa Electric': 'Yaskawa Electric / Motoman',
    'Omron Robotics': 'OMRON Robotics',
    'Siasun Robot & Automation': 'SIASUN Robot & Automation',
    'Denso Robotics': 'DENSO WAVE',
    'Mitsubishi Electric': 'Mitsubishi Electric FA',
    'Hyundai Robotics': 'HD Hyundai Robotics',
}

# arms-only entities: curated numerics (narrative financials in the source)
ROB_ARMS_DATA = {
    'Aubo Robotics': dict(cap=320, rev=48, profit=None, org='Private company'),
    'Carl Cloos Schweisstechnik': dict(cap=None, rev=260, profit=None, org='Subsidiary'),
    'Dobot': dict(cap=1300, rev=69, profit=-12, org='Publicly traded company'),
    'Elite Robots': dict(cap=None, rev=None, profit=None, org='Private company'),
    'Festo': dict(cap=None, rev=3800, profit=None, org='Private company'),
    'Hanwha Robotics': dict(cap=None, rev=8, profit=-22, org='Subsidiary'),
    'IGM Robotic Systems': dict(cap=None, rev=None, profit=None, org='Private company'),
    'JAKA Robotics': dict(cap=500, rev=56, profit=0.9, org='Private company'),
    'Kinova': dict(cap=None, rev=None, profit=None, org='Private company'),
    'Mecademic': dict(cap=None, rev=None, profit=None, org='Private company'),
    'Schunk': dict(cap=None, rev=630, profit=None, org='Private company'),
}
ROB_SECTORS_DEFAULT = ['Robotics', 'Industrial & Manufacturing']
ROB_SECTORS = {
    'Delta Electronics': ['Hardware', 'Industrial & Manufacturing', 'Robotics'],
    'HIWIN Technologies': ['Industrial & Manufacturing', 'Robotics', 'Hardware'],
    'Inovance Technology': ['Industrial & Manufacturing', 'Robotics', 'Automation'],
}


def xlsx_segment_sectors(segment):
    s = (segment or '').lower()
    if 'marketplace' in s:
        return ['Data', 'SaaS']
    if 'crowd' in s or 'managed' in s or 'outsourc' in s or 'expert' in s or 'workforce' in s:
        return ['Data', 'Professional Services']
    if 'licens' in s or 'content' in s or 'rights' in s:
        return ['Media & Entertainment', 'Data']
    if 'web' in s or 'crawl' in s or 'scrap' in s:
        return ['Data', 'SaaS']
    if 'tool' in s or 'software' in s or 'curation' in s or 'synthetic' in s or 'platform' in s:
        return ['Data', 'SaaS']
    return ['Data']


def xlsx_org(ownership_status):
    s = (ownership_status or '').strip().lower()
    if not s:
        return None
    if 'subsidiar' in s or 'amazon' in s and 'mechanical' in s:
        return 'Subsidiary'
    if s.startswith('public'):
        return 'Publicly traded company'
    if 'non-profit' in s or 'nonprofit' in s:
        return 'NGO'
    if s.startswith('private'):
        return 'Private company'
    return None

# Field-level justified replacements on existing records:
# (enterprise_id, field, new_value, reason)
REPLACEMENTS = [
    (2086, 'name', 'Donecle', 'Canonical casing of company name (source and official site use Donecle)'),
    (2086, 'description', None, 'Replace Licorne Society stub with sourced factual description'),  # value filled at runtime from ISE row
    (2086, 'sector', None, 'Enrich single generic label with source labels (append, max 5)'),
    (2208, 'name', 'Alteryx', "Fix import typo: 'Alterx' stub created from Dataiku competitor list is Alteryx"),
    (2208, 'description', None, 'Replace competitor-list stub with sourced factual description'),
    (2208, 'sector', None, 'Enrich generic ICT stub label with source labels (append)'),
    # canonical casing fixes for records matched by the lot-3 batches
    (2332, 'name', 'FANUC', 'Official all-caps spelling (FANUC Corporation)'),
    (2552, 'name', 'SE Ranking', 'Canonical casing of the product/company name'),
    (2676, 'name', 'Similarweb', 'Canonical casing of the company name'),
    (1676, 'name', 'CloudFactory', 'Canonical casing of the company name'),
    (1678, 'name', 'SuperAnnotate', 'Canonical casing of the company name'),
    (1674, 'name', 'TELUS Digital', 'Canonical casing of the company name'),
    (3829, 'name', 'Tower Semiconductor', 'Canonical casing of the company name'),
    (3033, 'revenue_millions', 16100, 'FY2025 group revenue (RMB 112.6B), more recent than stored FY value'),
    (3033, 'profit_millions', 4800, 'FY2025 net income attributable to shareholders (RMB 33.8B), more recent'),
    (2212, 'capitalization', 1700, 'Market cap as of 2026-09-30, more recent than stored value'),
    (2212, 'revenue_millions', 343.2, 'FY2025 revenue, more recent than stored value'),
    (2212, 'profit_millions', -88.5, 'FY2025 net loss, more recent than stored value'),
    (2212, 'organization_type', 'Publicly traded company', 'Amplitude has been listed on Nasdaq since its 2021 direct listing'),
    (16, 'funds_raised', 833, 'Cumulative funding through Series F (Dec 2022), more complete than stored 600'),
    (2468, 'description', None, 'Replace competitor-list stub with sourced factual description'),
]

FILL_FIELDS = [
    'sector', 'organization_type', 'country', 'headquarter_city', 'founded_year',
    'description', 'website', 'capitalization', 'funds_raised', 'revenue_millions',
    'profit_millions', 'main_investors', 'main_competitors', 'strategic_partnerships',
    'company_status', 'end_year', 'end_reason',
]

# --------------------------------------------------------------------------- record builders

def build_ise_records():
    rows = read_csv('ISE_Licia_Shi.csv', ',')
    recs = []
    for r in rows:
        name = NAME_OVERRIDES.get(r['name'].strip(), r['name'].strip())
        cap = num(r['capitalization'])
        if cap is None:
            cap = num(r['last_valuation_musd'])  # private valuation -> capitalization (repo practice)
        recs.append(dict(
            source='ISE_Licia_Shi.csv', source_name=r['name'].strip(), name=name,
            sector=r['sector'].strip(), country=r['country'].strip() or None,
            headquarter_city=r['headquarter_city'].strip() or None,
            founded_year=int(r['founded_year']) if r['founded_year'].strip().isdigit() else None,
            description=r['description'].strip(),
            website=(r['website'].strip() or None),
            capitalization=cap, funds_raised=num(r['funds_raised']),
            revenue_millions=num(r['revenue_millions']), profit_millions=num(r['profit_millions']),
            main_investors=clean_list(r['main_investors']),
            main_competitors=clean_list(r['main_competitors']),
            strategic_partnerships=clean_list(r['strategic_partnerships']),
            company_status=(r['company_status'].strip() or None),
            end_year=int(r['end_year']) if r['end_year'].strip().isdigit() else None,
            end_reason=(None if r['end_reason'].strip() in ('', 'NA') else r['end_reason'].strip()),
            organization_type=OWNERSHIP_TO_ORG.get(r['ownership'].strip()),
        ))
    return recs


def build_vg_records():
    rows = read_csv('Video_Game_Publishers_Key_Players_guerreau.csv', ';')
    recs = []
    for r in rows:
        src_name = r['Company'].strip()
        cur = VG[src_name]
        name = NAME_OVERRIDES.get(src_name, src_name)
        desc = '\n\n'.join(p.strip() for p in (r['History'], r['Value proposition'], r['Business model']) if p and p.strip())
        recs.append(dict(
            source='Video_Game_Publishers_Key_Players_guerreau.csv', source_name=src_name, name=name,
            sector=', '.join(cur['sectors']), country=cur['country'], headquarter_city=cur['city'],
            founded_year=cur['founded'], description=desc, website=None,
            capitalization=cur['cap'], funds_raised=None,
            revenue_millions=cur['rev'], profit_millions=cur['profit'],
            main_investors=cur['investors'],
            main_competitors=clean_list(r['Main competitors']),
            strategic_partnerships=clean_list(r['Main partners']),
            company_status='Active', end_year=None, end_reason=None,
            organization_type=cur['org'],
        ))
    return recs


def build_bi_records():
    rows = read_csv('acteurs_business_intelligence_ (1).csv', ',')
    recs = []
    for r in rows:
        src_name = r["Nom de l'entreprise"].strip()
        cur = BI[src_name]
        if cur.get('existing'):
            # matched existing enterprise: handled purely through fill/replacement logic
            recs.append(dict(source='acteurs_business_intelligence_ (1).csv', source_name=src_name,
                             name=NAME_OVERRIDES.get(src_name, src_name), existing_only=True))
            continue
        name = NAME_OVERRIDES.get(src_name, src_name)
        recs.append(dict(
            source='acteurs_business_intelligence_ (1).csv', source_name=src_name, name=name,
            sector=', '.join(cur['sectors']) if cur.get('sectors') else None,
            country=cur['country'], headquarter_city=cur['city'],
            founded_year=cur['founded'], description=cur['desc'], website=cur.get('website'),
            capitalization=cur['cap'], funds_raised=cur['funds'],
            revenue_millions=cur['rev'], profit_millions=cur['profit'],
            main_investors=cur['investors'], main_competitors=clean_list(cur['competitors']),
            strategic_partnerships=cur['partners'],
            company_status=cur.get('status', 'Active'),
            end_year=cur.get('end_year'), end_reason=cur.get('end_reason'),
            organization_type=cur['org'],
        ))
    return recs

def build_neuro_records():
    rows = read_csv('companies_ai_neuroscience_psychology.csv', ',')
    recs = []
    for r in rows:
        src_name = r['Company'].strip()
        cur = NEURO[src_name]
        name = NAME_OVERRIDES.get(src_name, src_name)
        desc = '\n\n'.join(p.strip() for p in (r['History'], r['Value proposition'], r['Business model']) if p and p.strip())
        recs.append(dict(
            source='companies_ai_neuroscience_psychology.csv', source_name=src_name, name=name,
            sector=', '.join(cur['sectors']) if cur.get('sectors') else None,
            country=r['Country'].strip() or None,
            headquarter_city=r['Headquarters city'].strip() or None,
            founded_year=int(r['Founding date']) if r['Founding date'].strip().isdigit() else None,
            description=desc, website=None,
            capitalization=num(r['Market capitalization']), funds_raised=num(r['Funds raised']),
            revenue_millions=num(r['Revenue']), profit_millions=num(r['Profit']),
            main_investors=clean_list(r['Main investors']),
            main_competitors=clean_list(r['Main competitors']),
            strategic_partnerships=clean_list(r['Main partners']),
            company_status='Active', end_year=None, end_reason=None,
            organization_type=cur.get('org'),
        ))
    return recs

def build_geo_records():
    rows = read_csv('GEO_market VF - Jiahe et Robinson.csv', ',')
    recs = []
    for r in rows:
        src_name = r['company_name'].strip()
        name = NAME_OVERRIDES.get(src_name, src_name)
        desc = '\n\n'.join(p.strip() for p in (r['history'], r['value_proposition'], r['business_model']) if p and p.strip())
        sectors = GEO_SEGMENT_SECTORS.get(r['apriori_segment'].strip(), ['Marketing', 'SaaS'])
        recs.append(dict(
            source='GEO_market VF - Jiahe et Robinson.csv', source_name=src_name, name=name,
            sector=', '.join(sectors), country=clean_country(r['country']),
            headquarter_city=(r['headquarters_city'].strip() or None),
            founded_year=first_year(r['founding_date']),
            description=desc, website=None,
            capitalization=num(r['market_capitalization (M$)']),
            funds_raised=num(r['funds_raised (en M$)']),
            revenue_millions=num(r['revenue (en M$)']),
            profit_millions=num(r['profit (en M$)']),
            main_investors=clean_list(r['main_investors']),
            main_competitors=clean_list(r['main_competitors']),
            strategic_partnerships=clean_list(r['main_partners']),
            company_status='Active', end_year=None, end_reason=None,
            organization_type='Publicly traded company' if src_name in GEO_PUBLIC else None,
        ))
    return recs


def build_photonics_records():
    rows = read_csv('Database_Photonics_Interconnect_Beroud_Faroux_Marcilhacy.csv', ',')
    recs = []
    for r in rows:
        src_name = r['Name'].strip()
        name = NAME_OVERRIDES.get(src_name, src_name)
        desc = '\n\n'.join(p.strip() for p in (r['History'], r['Value proposition'], r['Business model']) if p and p.strip())
        if src_name in PHO_EQUIPMENT:
            sectors = ['Semiconductors', 'Industrial & Manufacturing']
        elif src_name in PHO_FOUNDRY:
            sectors = ['Semiconductors']
        elif src_name in PHO_OPTICS:
            sectors = ['Semiconductors', 'Hardware', 'Infrastructure']
        else:
            sectors = ['Semiconductors', 'Hardware']
        cap = num(r['Market capitalization (USD million, 6 October 2026)'])
        recs.append(dict(
            source='Database_Photonics_Interconnect_Beroud_Faroux_Marcilhacy.csv', source_name=src_name, name=name,
            sector=', '.join(sectors), country=clean_country(r['Country']),
            headquarter_city=(r['Headquarters city'].strip() or None),
            founded_year=first_year(r['Founding date']),
            description=desc, website=None,
            capitalization=cap, funds_raised=num(r['Funds raised']),
            revenue_millions=num(r['Revenue']), profit_millions=num(r['Profit']),
            main_investors=clean_list(r['Main investors']),
            main_competitors=clean_list(r['Main competitors']),
            strategic_partnerships=clean_list(r['Main partners']),
            company_status='Active', end_year=None, end_reason=None,
            organization_type='Publicly traded company' if cap is not None else None,
        ))
    return recs


def build_robotics_records():
    corrected = read_csv('robotics-companies-corrected.csv', ';', encoding='cp1252')
    arms = read_csv('Robotic_Arms_Key_Players.csv', ';', encoding='cp1252')
    recs = []
    covered = set()
    for r in corrected:
        src_name = r['name'].strip()
        covered.add(norm_name(src_name))
        fix = ROB_FIX.get(src_name, {})
        name = NAME_OVERRIDES.get(src_name, src_name)
        org = fix.get('org') or ('Publicly traded company' if r['organization_type'].strip() == 'Public' else 'Private company')
        recs.append(dict(
            source='robotics-companies-corrected.csv', source_name=src_name, name=name,
            sector=', '.join(ROB_SECTORS.get(src_name, ROB_SECTORS_DEFAULT)),
            country=clean_country(r['country']),
            headquarter_city=(r['headquarter_city'].strip() or None),
            founded_year=int(r['founded_year']) if r['founded_year'].strip().isdigit() else None,
            description=r['description'].strip(), website=None,
            capitalization=fix['cap'] if 'cap' in fix else num_eu(r['capitalization']),
            funds_raised=num_eu(r['funds_raised']),
            revenue_millions=fix['rev'] if 'rev' in fix else num_eu(r['revenue_millions']),
            profit_millions=fix['profit'] if 'profit' in fix else num_eu(r['profit_millions']),
            main_investors=clean_list(r['main_investors']),
            main_competitors=clean_list(r['main_competitors']),
            strategic_partnerships=clean_list(r['strategic_partnerships']),
            company_status='Active', end_year=None, end_reason=None,
            organization_type=org,
        ))
    for r in arms:
        src_name = r['Company'].strip()
        if src_name in ROB_ARMS_EQUIV or norm_name(src_name) in covered:
            continue  # covered by the corrected file (canonical source)
        cur = ROB_ARMS_DATA[src_name]
        name = NAME_OVERRIDES.get(src_name, src_name)
        desc = '\n\n'.join(p.strip() for p in (r['History'], r['Value proposition'], r['Business model']) if p and p.strip())
        recs.append(dict(
            source='Robotic_Arms_Key_Players.csv', source_name=src_name, name=name,
            sector=', '.join(ROB_SECTORS.get(src_name, ROB_SECTORS_DEFAULT)),
            country=clean_country(r['Country']),
            headquarter_city=(r['Headquarters city'].strip() or None),
            founded_year=first_year(r['Founding date']),
            description=desc, website=None,
            capitalization=cur['cap'], funds_raised=None,
            revenue_millions=cur['rev'], profit_millions=cur['profit'],
            main_investors=clean_list(r['Main investors']),
            main_competitors=clean_list(r['Main competitors']),
            strategic_partnerships=clean_list(r['Main partners']),
            company_status='Active', end_year=None, end_reason=None,
            organization_type=cur['org'],
        ))
    return recs


def build_dataannot_records():
    import openpyxl
    path = os.path.join(FOLDER, 'ai_data_companies_comparison.xlsx')
    if not os.path.exists(path):
        path = os.path.join(FOLDER, 'Archives_Iren', 'ai_data_companies_comparison.xlsx')
    wb = openpyxl.load_workbook(path, read_only=True)
    segments = {}
    seg_rows = list(wb['Segments and tiers'].iter_rows(values_only=True))
    for row in seg_rows[1:]:
        if row and row[0] and row[1] and len(str(row[0])) < 80:
            segments[str(row[0]).strip()] = str(row[1]).strip()
    recs = []
    for sheet in ('My DB', 'Main actors'):
        rows = list(wb[sheet].iter_rows(values_only=True))
        header = [str(c).strip() for c in rows[0]]
        for row in rows[1:]:
            if not row or not row[0]:
                continue
            r = dict(zip(header, [('' if c is None else str(c).strip()) for c in row]))
            src_name = r['name']
            name = NAME_OVERRIDES.get(src_name, src_name)
            desc = '\n\n'.join(p for p in (r.get('history', ''), r.get('value_proposition', ''), r.get('business_model', '')) if p)
            sectors = xlsx_segment_sectors(segments.get(src_name))
            recs.append(dict(
                source=f'ai_data_companies_comparison.xlsx [{sheet}]', source_name=src_name, name=name,
                sector=', '.join(sectors), country=clean_country(r.get('country')),
                headquarter_city=clean_city(r.get('headquarter_city')),
                founded_year=first_year(r.get('founded_year')),
                description=desc, website=None,
                capitalization=num(r.get('capitalization_musd')),
                funds_raised=num(r.get('funds_raised_musd')),
                revenue_millions=num(r.get('revenue_musd')),
                profit_millions=num(r.get('profit_musd')),
                main_investors=clean_list(r.get('main_investors')),
                main_competitors=clean_list(r.get('main_competitors')),
                strategic_partnerships=clean_list(r.get('main_partners')),
                company_status='Active', end_year=None, end_reason=None,
                organization_type=xlsx_org(r.get('ownership_status')),
            ))
    wb.close()
    return recs

# --------------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--apply', action='store_true', help='write changes (default: preview)')
    args = ap.parse_args()

    ontology = load_ontology()
    records = (build_ise_records() + build_vg_records() + build_bi_records()
               + build_neuro_records() + build_geo_records() + build_photonics_records()
               + build_robotics_records() + build_dataannot_records())

    # sector validation
    bad = []
    for rec in records:
        if rec.get('existing_only') or not rec.get('sector'):
            continue
        labels = [s.strip() for s in rec['sector'].split(',')]
        if len(labels) > 5:
            bad.append((rec['name'], 'more than 5 labels'))
        for lab in labels:
            if lab not in ontology:
                bad.append((rec['name'], lab))
    if bad:
        print('UNCONTROLLED SECTOR LABELS:', bad)
        sys.exit(1)

    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    db_by_norm = {}
    for row in cur.execute('SELECT * FROM enterprises'):
        db_by_norm.setdefault(norm_name(row['name']), []).append(row)

    # Records whose name will be corrected must also match under their corrected
    # name, otherwise the import would create a duplicate (e.g. Alterx -> Alteryx).
    for rid, field, value, _reason in REPLACEMENTS:
        if field == 'name' and value:
            key = norm_name(value)
            if key not in db_by_norm:
                row = cur.execute('SELECT * FROM enterprises WHERE id=?', (rid,)).fetchone()
                if row is not None:
                    db_by_norm[key] = [row]

    audit = []
    creates, updates, skips = [], [], []

    # resolve the ISE Donecle description for the replacement table
    donecle_desc = next(r['description'] for r in records if r.get('name') == 'Donecle')
    donecle_sector_src = next(r['sector'] for r in records if r.get('name') == 'Donecle')
    mixpanel_desc = BI['Mixpanel']['desc']
    repl = []
    for rid, field, value, reason in REPLACEMENTS:
        if rid == 2086 and field == 'description':
            value = donecle_desc
        if rid == 2086 and field == 'sector':
            existing = cur.execute('SELECT sector FROM enterprises WHERE id=2086').fetchone()['sector'] or ''
            labels = [s.strip() for s in existing.split(',') if s.strip()]
            for lab in [s.strip() for s in donecle_sector_src.split(',')]:
                if lab not in labels:
                    labels.append(lab)
            value = ', '.join(labels[:5])
        if rid == 2468 and field == 'description':
            value = mixpanel_desc
        if rid == 2208 and field == 'description':
            value = BI['Alteryx']['desc']
        if rid == 2208 and field == 'sector':
            existing = cur.execute('SELECT sector FROM enterprises WHERE id=2208').fetchone()['sector'] or ''
            labels = [s.strip() for s in existing.split(',') if s.strip()]
            for lab in BI['Alteryx']['sectors']:
                if lab not in labels:
                    labels.append(lab)
            value = ', '.join(labels[:5])
        repl.append((rid, field, value, reason))

    for rec in records:
        key = norm_name(rec['name'])
        matches = db_by_norm.get(key, [])
        if rec.get('existing_only'):
            # IBM, SAP, Dataiku, Celonis, Amplitude: handled below through fills/replacements
            target = matches[0] if matches else None
            skips.append((rec['source_name'], 'existing entity; field-level fill/replace only',
                          target['id'] if target else None))
            continue
        if len(matches) > 1:
            audit.append(dict(source=rec['source'], name=rec['name'], action='ambiguous',
                              candidates=[m['id'] for m in matches]))
            continue
        if matches:
            row = matches[0]
            changes = {}
            for f in FILL_FIELDS:
                new = rec.get(f)
                old = row[f]
                if new is None:
                    continue
                if old is None or (isinstance(old, str) and old.strip() in ('', 'NA')):
                    changes[f] = (old, new)
            if changes:
                updates.append((row['id'], rec['name'], changes))
                audit.append(dict(source=rec['source'], name=rec['name'], action='updated',
                                  id=row['id'], fills={k: v[1] for k, v in changes.items()}))
            else:
                skips.append((rec['source_name'], 'already complete', row['id']))
                audit.append(dict(source=rec['source'], name=rec['name'], action='skipped', id=row['id']))
        else:
            creates.append(rec)
            audit.append(dict(source=rec['source'], name=rec['name'], action='created'))

    # justified replacements (only when the stored value still differs)
    applied_repl = []
    for rid, field, value, reason in repl:
        row = cur.execute('SELECT * FROM enterprises WHERE id=?', (rid,)).fetchone()
        if row is None:
            continue
        if row[field] == value:
            continue
        applied_repl.append((rid, field, row[field], value, reason))
        audit.append(dict(action='replaced', id=rid, field=field, old=row[field], new=value, reason=reason))

    print(f"preview: {len(creates)} creations, {len(updates)} fill-updates, "
          f"{len(applied_repl)} justified replacements, {len(skips)} skips")
    for c in creates:
        print(f"  CREATE {c['name']!r} [{c['sector']}] ({c['country']})")
    for uid, uname, ch in updates:
        print(f"  UPDATE #{uid} {uname!r}: fill {sorted(ch.keys())}")
    for rid, field, old, new, reason in applied_repl:
        print(f"  REPLACE #{rid}.{field}: {str(old)[:50]!r} -> {str(new)[:50]!r} ({reason})")
    for s in skips:
        print(f"  SKIP {s[0]!r}: {s[1]} (id={s[2]})")

    if args.apply:
        ensure_change_log(con)
        try:
            cur.execute('BEGIN')
            for c in creates:
                set_context(con, f"{SOURCE_TAG} + {c['source']}",
                            'Created from complementIren research batch (is_validated=3)')
                cur.execute(
                    '''INSERT INTO enterprises
                       (name, sector, organization_type, country, headquarter_city, founded_year,
                        description, website, capitalization, funds_raised, revenue_millions,
                        profit_millions, main_investors, main_competitors, strategic_partnerships,
                        company_status, end_year, end_reason, is_validated)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,3)''',
                    (c['name'], c['sector'], c['organization_type'], c['country'],
                     c['headquarter_city'], c['founded_year'], c['description'], c['website'],
                     c['capitalization'], c['funds_raised'], c['revenue_millions'],
                     c['profit_millions'], c['main_investors'], c['main_competitors'],
                     c['strategic_partnerships'], c['company_status'], c['end_year'], c['end_reason']))
            for uid, uname, changes in updates:
                src = next((r['source'] for r in records if r['name'] == uname), '')
                set_context(con, f'{SOURCE_TAG} + {src}', 'Fill of a previously empty field')
                sets = ', '.join(f'{f}=?' for f in changes)
                cur.execute(f"UPDATE enterprises SET {sets}, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                            [v[1] for v in changes.values()] + [uid])
            for rid, field, old, value, reason in applied_repl:
                set_context(con, SOURCE_TAG, reason)
                cur.execute(f"UPDATE enterprises SET {field}=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                            (value, rid))
            reset_context(con)
            con.commit()
            print('APPLIED.')
        except Exception:
            con.rollback()
            raise
        os.makedirs(os.path.dirname(AUDIT_PATH), exist_ok=True)
        with open(AUDIT_PATH, 'w', encoding='utf-8') as f:
            json.dump(dict(date='2026-12-01', sources=[
                'complementIren/ISE_Licia_Shi.csv',
                'complementIren/Video_Game_Publishers_Key_Players_guerreau.csv',
                "complementIren/acteurs_business_intelligence_ (1).csv",
                'complementIren/companies_ai_neuroscience_psychology.csv',
                'complementIren/GEO_market VF - Jiahe et Robinson.csv',
                'complementIren/Database_Photonics_Interconnect_Beroud_Faroux_Marcilhacy.csv',
                'complementIren/robotics-companies-corrected.csv',
                'complementIren/Robotic_Arms_Key_Players.csv',
                'complementIren/ai_data_companies_comparison.xlsx'],
                reliability='0.60-0.80 (student research batches citing primary sources, facts 2025-2026)',
                eur_usd_rate=EUR, operations=audit), f, ensure_ascii=False, indent=2)
        print(f'audit written to {AUDIT_PATH}')
    else:
        print('(preview only; run with --apply to write)')
    con.close()


if __name__ == '__main__':
    main()
