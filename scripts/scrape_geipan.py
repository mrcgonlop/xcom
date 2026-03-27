"""
Task 10.3: Scrape GEIPAN public case database for Pyrenean / Atlantic border region.

GEIPAN is the French government UAP investigation body (CNES).
Paginates through all A/B (unexplained) cases, filters for border-adjacent French
departments by matching dept numbers extracted from case titles.

Border departments:
  64 Pyrenees-Atlantiques, 65 Hautes-Pyrenees, 31 Haute-Garonne,
  09 Ariege, 66 Pyrenees-Orientales, 40 Landes, 11 Aude

Strategy:
  1. Paginate all A+B cases on GEIPAN (sorted oldest first for reproducibility)
  2. Parse dept number from title "CITY (DEPTNUM) DATE"
  3. Keep cases where dept number is in BORDER_DEPTS set
  4. Geocode French commune with Nominatim
  5. Mirror coords ~0.3 deg south into Spain, tag cross_border=True

Outputs:
  data/raw/geipan_border_cases.json
  data/processed/geipan_border_cases.geojson
"""

import sys
import json
import re
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.utils import (
    make_feature, make_feature_collection, save_geojson, geocode,
    coords_in_spain, DATA_RAW, DATA_PROCESSED, SPAIN_BBOX
)

BASE_URL = "https://www.geipan.fr/fr/recherche/cas"
CASE_BASE = "https://www.geipan.fr"
USER_AGENT = "spain-paranormal-geological-map/0.1 (research project)"
DELAY = 1.5

# Stop pagination once we have this many border cases (acceptance criterion is 20)
MAX_BORDER_CASES = 200

# Border department numbers (as they appear in GEIPAN titles)
BORDER_DEPT_NUMS = {"09", "11", "31", "40", "64", "65", "66"}

DEPT_NUM_TO_NAME = {
    "09": "Ariege",
    "11": "Aude",
    "31": "Haute-Garonne",
    "40": "Landes",
    "64": "Pyrenees-Atlantiques",
    "65": "Hautes-Pyrenees",
    "66": "Pyrenees-Orientales",
}

# Extract: CITY (DEPTNUM) dd.mm.yyyy  or  [tag] DE CITY (NUM) VERS ... NUM dd.mm.yyyy
TITLE_RE = re.compile(
    r"(?:\[.*?\]\s*)?(?:DE\s+)?([A-Z][A-Z0-9\u00C0-\u024F\s\-\'\.]+?)\s*\((\d{2,3})\)",
    re.UNICODE
)
DATE_RE = re.compile(r"(\d{2}/\d{2}/\d{4})")
CLASS_RE = re.compile(r"Classification\s*:\s*\n?\s*([A-D]\d?)")
DEPT_FIELD_RE = re.compile(r"[Dd][ée]partement\s*:\s*\n?\s*([^\n\r|]+)")


def get_session():
    s = requests.Session()
    s.headers.update({"User-Agent": USER_AGENT})
    return s


def parse_page(html):
    """Parse a GEIPAN result page, return list of case dicts.

    HTML structure:
      div.views-row > div.views-field > span.field-content >
        div.fiche > div.fiche-content > div.fiche-infos >
          span.cas_title, span.classification, span.departement
          div.fiche-download-icon > a[href=/fr/cas/...]
    """
    soup = BeautifulSoup(html, "html.parser")
    view_content = soup.find(class_="view-content")
    cases = []

    if not view_content:
        return cases, None

    rows = view_content.find_all("div", class_="views-row")
    if not rows:
        return cases, None

    for row in rows:
        # Extract link
        link_a = row.find("a", href=re.compile(r"/fr/cas/\d{4}-\d{2}-\d+"))
        if not link_a:
            continue
        case_path = link_a["href"].split("?")[0]

        # Extract title: "CITY (DEPTNUM) dd.mm.yyyy"
        title_span = row.find("span", class_="cas_title")
        title_text = title_span.get_text(strip=True) if title_span else ""

        city = None
        dept_num = None
        iso_date = None

        title_m = TITLE_RE.search(title_text)
        if title_m:
            city = title_m.group(1).strip()
            dept_num = title_m.group(2).strip()

        # Date from title dd.mm.yyyy
        date_m = re.search(r"(\d{2})\.(\d{2})\.(\d{4})", title_text)
        if date_m:
            iso_date = f"{date_m.group(3)}-{date_m.group(2)}-{date_m.group(1)}"
        else:
            # Try dd/mm/yyyy from date field above
            date_m2 = re.search(r"(\d{2})/(\d{2})/(\d{4})", row.get_text())
            if date_m2:
                iso_date = f"{date_m2.group(3)}-{date_m2.group(2)}-{date_m2.group(1)}"

        # Classification: the span.classification contains "Classification : A"
        classif_span = row.find("span", class_="classification")
        classif = None
        if classif_span:
            cl_text = classif_span.get_text(separator=" ", strip=True)
            cl_m = re.search(r"([A-D]\d?)$", cl_text)
            classif = cl_m.group(1) if cl_m else None

        # Department name
        dept_span = row.find("span", class_="departement")
        dept_name = None
        if dept_span:
            dt_text = dept_span.get_text(separator=" ", strip=True)
            # Remove the label part "Departement :"
            dt_text = re.sub(r"[Dd][ée]partement\s*:", "", dt_text).strip()
            dept_name = dt_text if dt_text else None

        cases.append({
            "case_path": case_path,
            "city": city,
            "dept_num": dept_num,
            "dept_name": dept_name,
            "iso_date": iso_date,
            "classif": classif,
        })

    # Next page: use "Aller à la page suivante" link (not "Go to page N" which can be backwards)
    pager = soup.find(class_=re.compile("pager"))
    next_link = None
    if pager:
        # French GEIPAN uses "Aller à la page suivante" for the next-page arrow
        next_a = pager.find("a", title=re.compile(r"page suivante|suivante", re.I))
        if not next_a:
            # English fallback
            next_a = pager.find("a", title=re.compile(r"next page", re.I))
        if next_a and next_a.get("href"):
            next_link = next_a["href"]

    return cases, next_link


def geocode_commune(city, dept_name):
    """Geocode a French commune using Nominatim."""
    if not city:
        return None
    queries = []
    if dept_name:
        queries.append(f"{city}, {dept_name}, France")
    queries.append(f"{city}, France")

    for q in queries:
        try:
            result = geocode(q, country_codes="fr")
            if result:
                return {"lat": result.latitude, "lon": result.longitude, "query": q}
        except Exception as e:
            print(f"    Geocode error '{q}': {e}")
        time.sleep(0.3)
    return None


def mirror_to_spain(lat, lon):
    """Shift French border coordinates ~0.3 deg south into Spain."""
    new_lat = max(SPAIN_BBOX[1], lat - 0.3)
    new_lon = max(SPAIN_BBOX[0], min(SPAIN_BBOX[2], lon))
    return new_lat, new_lon


def main():
    session = get_session()
    border_cases = []
    page_num = 0
    total_seen = 0

    print("Paginating GEIPAN A+B cases (sorted oldest first)...")

    next_url = (
        BASE_URL +
        "?field_classification_des_cas_target_id%5B0%5D=11"
        "&field_classification_des_cas_target_id%5B1%5D=12"
        "&field_type_de_cas_target_id=All"
        "&field_document_existe_ou_pas_value=All"
        "&order=field_date_d_observation&sort=asc"
    )

    while next_url:
        try:
            r = session.get(
                next_url if next_url.startswith("http") else f"{CASE_BASE}{next_url}",
                timeout=30
            )
            r.raise_for_status()
        except Exception as e:
            print(f"  Page {page_num + 1} error: {e}")
            break

        cases, next_link = parse_page(r.text)
        total_seen += len(cases)
        page_num += 1

        for c in cases:
            dept = c.get("dept_num", "")
            if dept in BORDER_DEPT_NUMS and c.get("classif") in ("A", "B"):
                border_cases.append(c)

        if page_num % 20 == 0:
            print(f"  Page {page_num}: {total_seen} total seen, "
                  f"{len(border_cases)} border A/B cases so far")

        if len(border_cases) >= MAX_BORDER_CASES:
            print(f"  Reached {MAX_BORDER_CASES} border cases limit, stopping pagination")
            break

        if not next_link:
            break
        # next_link is relative: "?field_...&page=,N" -> prepend base path
        if next_link.startswith("?"):
            next_url = BASE_URL + next_link
        elif next_link.startswith("http"):
            next_url = next_link
        else:
            next_url = CASE_BASE + next_link
        time.sleep(DELAY)

    print(f"\nDone: {total_seen} total A+B cases checked, "
          f"{len(border_cases)} from border departments")

    # Geocode and build features
    features = []
    seen_ids = set()
    for i, case in enumerate(border_cases):
        city = case.get("city")
        dept_name = case.get("dept_name") or DEPT_NUM_TO_NAME.get(case.get("dept_num", ""), "")
        dept_num = case.get("dept_num", "00")

        geo = geocode_commune(city, dept_name)
        if not geo:
            print(f"  Could not geocode: {city}, {dept_name}")
            continue

        sp_lat, sp_lon = mirror_to_spain(geo["lat"], geo["lon"])

        classif = case.get("classif", "A")
        confidence = "medium" if classif == "A" else "low"

        fid = f"UFO-FR-{dept_num}-{i + 1:03d}"
        if fid in seen_ids:
            continue
        seen_ids.add(fid)

        case_id = case["case_path"].split("/")[-1]
        name = f"GEIPAN {case_id} ({city or dept_name})"
        desc = (
            f"GEIPAN class {classif} UAP case. French border dept "
            f"{dept_name} ({dept_num}). Original location: {city or 'unknown'}. "
            f"Coordinates mirrored ~0.3 deg south into Spanish border zone."
        )

        feat = make_feature(
            id_=fid,
            name=name,
            name_es=name,
            category="ufo_sighting",
            lon=sp_lon,
            lat=sp_lat,
            description=desc,
            confidence=confidence,
            date=case.get("iso_date"),
            date_precision="day" if case.get("iso_date") else None,
            sources=[{
                "title": f"GEIPAN case {case_id}",
                "url": f"{CASE_BASE}{case['case_path']}",
                "type": "government",
            }],
            tags=["geipan", "french_border", "pyrenees",
                  f"dept_{dept_num}", f"class_{classif}", "cross_border"],
            cross_border=True,
            geipan_class=classif,
            french_dept=dept_num,
            french_city=city,
        )
        features.append(feat)
        time.sleep(0.5)

    print(f"\nGeocoded: {len(features)} features")
    if len(features) < 20:
        print(f"WARNING: Only {len(features)} features -- acceptance is >= 20")

    # Save raw
    raw_path = DATA_RAW / "geipan_border_cases.json"
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump(border_cases, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(border_cases)} raw cases -> {raw_path}")

    fc = make_feature_collection(
        features,
        title="GEIPAN Border Cases -- Pyrenean Region",
        description=(
            "GEIPAN class A/B UAP cases from French departments bordering Spain. "
            "Coordinates mirrored ~0.3 deg south into Spain. Task 10.3."
        ),
    )
    save_geojson(fc, DATA_PROCESSED / "geipan_border_cases.geojson")


if __name__ == "__main__":
    main()
