class_name Lens
extends RefCounted
## Lens colouring, ported one-for-one from web/src/lens.ts and web/src/colors.ts so the
## 4X view classifies every hex exactly like the 2D atlas.

const BIOME_COLORS := {
	"tropical_forest": Color("#2f6b3c"),
	"temperate_forest": Color("#6a9a4a"),
	"shrubland": Color("#c9b27c"),
	"grassland": Color("#b9c47a"),
	"cropland": Color("#e1cf8f"),
	"wetland": Color("#6aa49a"),
	"barren": Color("#c4beb4"),
	"urban": Color("#b5524a"),
	"water": Color("#7d9cc4"),
}
const RAMP: Array[Color] = [Color("#ffffcc"), Color("#a1dab4"), Color("#41b6c4"), Color("#2c7fb8"), Color("#253494")]
const NO_DATA := Color("#9aa0a6")
const WONDER := Color("#7b3fa0")
const BEACON := Color("#1f78b4")
const COMPUTE := Color("#e66101")
const MUTE_TOWARD := Color("#f3f1ec")

var id: String = "terrain"
var metric: String = ""
var level: String = ""
var is_data_lens: bool = false

var _order: Array = []
var _cma: Dictionary = {}
var _pr: Dictionary = {}
var _breaks: Array = []
var _ramp: Array = []


static func mute(c: Color, toward: Color, amount: float) -> Color:
	# colors.ts mute(): per-channel blend rounded to 8 bits.
	var r := roundf(c.r8 + (toward.r8 - c.r8) * amount)
	var g := roundf(c.g8 + (toward.g8 - c.g8) * amount)
	var b := roundf(c.b8 + (toward.b8 - c.b8) * amount)
	return Color8(int(r), int(g), int(b))


static func quantile_breaks(values: Array, n: int) -> Array:
	var xs := values.duplicate()
	xs.sort()
	var breaks := []
	for i in range(1, n):
		var idx := mini(xs.size() - 1, int(floor(float(i * xs.size()) / n)))
		breaks.append(float(xs[idx]) if idx >= 0 else 0.0)
	return breaks


func class_of(v: float) -> int:
	var c := 0
	while c < _breaks.size() and v >= float(_breaks[c]):
		c += 1
	return c


func biome_color(b: int) -> Color:
	if b < 0 or b >= _order.size():
		return NO_DATA
	return BIOME_COLORS.get(_order[b], NO_DATA)


func muted(b: int) -> Color:
	return mute(biome_color(b), MUTE_TOWARD, 0.72)


## Lenses that colour states by one metric (regions.json "er"), as lens.ts STATE_LENSES.
const STATE_LENSES := {
	"economy_gdp": "gdp_per_capita",
	"science": "science_works_per_100k",
	"venture_capital": "vc_per_capita",
}
## Lenses that colour metropolises by one metric, as lens.ts MEASURE_LENSES (plus business_density).
const MEASURE_LENSES := {
	"business_density": "business_locations_per_1k",
	"stem_workforce": "stem_share_pct",
	"research_chairs": "research_chairs_per_100k",
	"ai_talent": "ai_works_share_pct",
	"digital_access": "household_internet_pct",
	"tech_funding": "tech_funding_per_capita",
	"patents_ip": "patents_per_100k",
	"intl_patents": "pct_patents_per_100k",
	"federal_reach": "federal_reach",
}
var _strict_cma: bool = false ## business_density: conurbations are grey (lens.ts)
var _outcome: Dictionary = {} ## innovation_chain: cma id -> Track 1 label

## Track 1 diagnoses (score_pipeline.py labels) -> Okabe-Ito colours, as lens.ts OUTCOME_COLORS.
const OUTCOME_COLORS := {
	"Chain works": Color("#009e73"),
	"Science ahead of startups": Color("#e69f00"),
	"Patents leaking abroad": Color("#d55e00"),
	"Startups ahead of scaleups": Color("#cc79a7"),
	"Growth ahead of research": Color("#56b4e9"),
	"Low across stages / No clear break": Color("#f0e442"),
}


static func build(bundle: Dictionary, lens_id: String) -> Lens:
	var L := Lens.new()
	L.id = lens_id
	L._order = bundle["grid"].meta.get("biome_order", [])
	var regions: Dictionary = bundle["regions"]
	if STATE_LENSES.has(lens_id):
		# One official measure per state (er records; the hex's pr column is the state). GDP is published by
		# state only (INEGI PIBE); research works per 100k need CONAPO's state population.
		L.is_data_lens = true
		L.metric = STATE_LENSES[lens_id]
		L.level = "pr"
		var vals := []
		for r in regions.get("er", []):
			L._pr[r["id"]] = r
			var m: Variant = r["metrics"].get(L.metric)
			if typeof(m) == TYPE_DICTIONARY and m.get("status") == "ok":
				vals.append(float(m["value"]))
		L._breaks = quantile_breaks(vals, RAMP.size())
		L._ramp = RAMP.duplicate()
	elif MEASURE_LENSES.has(lens_id):
		# One measure per metropolis: classes from the scored metropolises; conurbations with a measured value use
		# the same classes (except business_density); N/A is grey, never 0; land outside every metropolis is muted.
		L.is_data_lens = true
		L.metric = MEASURE_LENSES[lens_id]
		L.level = "cma"
		L._strict_cma = lens_id == "business_density"
		var vals := []
		for c in regions.get("cma", []):
			L._cma[c["id"]] = c
			var m: Variant = c["metrics"].get(L.metric)
			if c.get("cmatype") == "B" and typeof(m) == TYPE_DICTIONARY and m.get("status") == "ok":
				vals.append(float(m["value"]))
		L._breaks = quantile_breaks(vals, RAMP.size())
		L._ramp = RAMP.duplicate()
	elif lens_id == "innovation_chain":
		# Track 1 diagnosis per metropolis (scores.json). Categories, not a ranking.
		L.is_data_lens = true
		L.level = "chain"
		for r in bundle["scores"].get("cma", {}).get("regions", []):
			L._outcome[r["id"]] = str(r["track1"]["outcome"]["label"])
	else:
		L.id = "terrain"
	return L


## The metric record this lens shows for a state, or null.
func state_metric(pr: String) -> Variant:
	var p: Variant = _pr.get(pr)
	return p["metrics"].get(metric) if p != null else null


func color_of(cma: String, pr: String, b: int) -> Color:
	if level == "cma":
		if cma == "":
			return muted(b)
		var c: Variant = _cma.get(cma)
		if c == null:
			return muted(b)
		if c.get("cmatype") != "B" and _strict_cma:
			return NO_DATA
		var m: Variant = c["metrics"].get(metric)
		if typeof(m) != TYPE_DICTIONARY or m.get("status") != "ok" or not I18n.is_number(m.get("value")):
			return NO_DATA
		var k := class_of(float(m["value"]))
		return _ramp[k] if k < _ramp.size() else NO_DATA
	if level == "pr":
		var m: Variant = state_metric(pr)
		if typeof(m) != TYPE_DICTIONARY or m.get("status") != "ok" or not I18n.is_number(m.get("value")):
			return NO_DATA
		var k := class_of(float(m["value"]))
		return _ramp[k] if k < _ramp.size() else NO_DATA
	if level == "chain":
		if cma == "":
			return muted(b)
		return OUTCOME_COLORS.get(_outcome.get(cma, ""), NO_DATA)
	return biome_color(b)


## Legend rows [Color, label], identical to lens.ts legend().
func legend(lang: String) -> Array:
	if level == "cma":
		var items := _ramp_legend(lang)
		items.append([NO_DATA, I18n.t("caEstimated" if _strict_cma else "noData", lang)])
		items.append([muted(0), I18n.t("outsideCma", lang)])
		return items
	if level == "pr":
		var items := _ramp_legend(lang)
		items.append([NO_DATA, I18n.t("noData", lang)])
		return items
	if level == "chain":
		var rows := []
		for k in OUTCOME_COLORS:
			rows.append([OUTCOME_COLORS[k], I18n.pick(I18n.OUTCOMES, k, lang)])
		rows.append([NO_DATA, I18n.pick(I18n.OUTCOMES, "not computable", lang)])
		rows.append([muted(0), I18n.t("outsideCma", lang)])
		return rows
	var out := []
	for b in _order:
		out.append([BIOME_COLORS.get(b, NO_DATA), I18n.pick(I18n.BIOME_LABELS, b, lang)])
	return out


func _ramp_legend(lang: String) -> Array:
	var d := I18n.decimals_for(metric)
	var label := I18n.pick(I18n.METRIC_LABELS, metric, lang)
	var items := []
	for i in range(_breaks.size() + 1):
		var lo: Variant = null if i == 0 else _breaks[i - 1]
		var hi: Variant = _breaks[i] if i < _breaks.size() else null
		var rng: String
		if lo == null:
			rng = "< " + I18n.num(float(hi) if hi != null else 0.0, lang, d)
		elif hi == null:
			rng = "≥ " + I18n.num(float(lo), lang, d)
		else:
			rng = I18n.num(float(lo), lang, d) + " – " + I18n.num(float(hi), lang, d)
		var col: Color = _ramp[i] if i < _ramp.size() else NO_DATA
		items.append([col, label + I18n.colon(lang) + " " + rng if i == 0 else rng])
	return items
