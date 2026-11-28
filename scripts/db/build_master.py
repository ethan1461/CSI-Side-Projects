"""Funeral-home master from the DB: business fields + booking counts only. Read-only."""
import csv, sys
from utils.query import query
OUT = sys.argv[1]
SQL = """
WITH bk AS (
  SELECT b.booking_id,
         s.shipper_funeral_home_id AS shipper_id,
         COALESCE(i.shipper_id, s.shipper_funeral_home_id) AS billto_id,
         STR_TO_DATE(b.registration_date, '%m/%d/%Y') AS reg
  FROM csi_bookings b
  JOIN csi_booking_shipper_information s ON s.booking_id = b.booking_id
  LEFT JOIN csi_new_shipper_to_invoice i ON i.booking_id = b.booking_id
  WHERE b.hidden = 0),
per_fh AS (
  SELECT fh_id, SUM(as_shipper) AS shipped, SUM(as_billto) AS billed,
         COUNT(DISTINCT booking_id) AS bookings, MIN(reg) AS first_dt, MAX(reg) AS last_dt
  FROM (SELECT booking_id, shipper_id AS fh_id, 1 AS as_shipper, 0 AS as_billto, reg FROM bk
        UNION ALL
        SELECT booking_id, billto_id, 0, 1, reg FROM bk WHERE billto_id <> shipper_id OR shipper_id IS NULL) u
  WHERE fh_id IS NOT NULL
  GROUP BY fh_id)
SELECT f.funeral_home_id, TRIM(f.funeral_home) AS name, f.type,
       c.city, r.region AS state, r.code AS state_code, co.country,
       g.funeral_home_group,
       COALESCE(p.bookings, 0) AS bookings, COALESCE(p.shipped, 0) AS shipped_as_shipper,
       COALESCE(p.billed, 0) AS billed_as_third_party,
       p.first_dt AS first_booking, p.last_dt AS last_booking
FROM csi_funeral_homes f
LEFT JOIN csi_cities c ON c.city_id = f.city_id
LEFT JOIN csi_regions r ON r.region_id = f.state_id
LEFT JOIN csi_countries co ON co.country_id = f.country_id
LEFT JOIN csi_funeral_home_groups g ON g.funeral_home_group_id = f.funeral_home_group_id
LEFT JOIN per_fh p ON p.fh_id = f.funeral_home_id
ORDER BY f.funeral_home_id"""
rows = query(SQL, as_dataframe=False)
with open(OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(len(rows), "homes;", sum(1 for r in rows if r["bookings"]), "with bookings")
