class_name Provenance
extends RefCounted
## Resolves the `source` string of a metric record to the raw inputs listed in provenance.json,
## so every figure in the 4X view can be traced to its publisher, table, vintage, fetch time and
## SHA-256 (the "anyone can check the figure" principle). Nothing here is typed in: the inputs
## come from the bundle and the matching is by source table id (INEGI, CONAHCYT, ...) or by publisher keyword.

## metric source text -> text in the provenance input's publisher line (the bundle's own wording).
const KEYWORDS := {
	"OpenAlex": "OpenAlex",
	"Censos Económicos 2024": "Censos Económicos 2024",
	"Censo de Población y Vivienda 2020": "Censo de Población y Vivienda 2020",
	"PIB por Entidad Federativa": "PIB por entidad federativa",
	"CONAPO, Proyecciones": "CONAPO, Conciliación demográfica",
	"Metrópolis de México 2020": "Metrópolis de México 2020",
	"DENUE": "DENUE",
	"SNII": "SNII",
	"IMPI": "IMPI",
	"ENDUTIH": "ENDUTIH",
	"REGPAT": "OECD STI Micro-data Lab",  # oecd_files records the publisher; the metric source names the database
}


static func inputs(bundle: Dictionary) -> Array:
	return bundle.get("provenance", {}).get("inputs", [])


## The provenance inputs a metric's source string refers to (deduplicated, in bundle order).
static func resolve(bundle: Dictionary, source: Variant) -> Array:
	if source == null:
		return []
	var s := str(source)
	var out := []
	for inp in inputs(bundle):
		var tid := str(inp.get("table_id", ""))
		var pub := str(inp.get("source", ""))
		var hit := tid.length() >= 4 and s.contains(tid)
		for k in KEYWORDS:
			if s.contains(k) and pub.contains(KEYWORDS[k]):
				hit = true
		if hit and not out.has(inp):
			out.append(inp)
	return out


static func short_sha(inp: Dictionary) -> String:
	var h := str(inp.get("sha256", ""))
	return h.substr(0, 12) + "…" if h.length() > 12 else h


static func fetched_date(inp: Dictionary) -> String:
	return str(inp.get("fetched_at", "")).substr(0, 10)
