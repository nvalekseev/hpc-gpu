from pathlib import Path

import pytest

from eugpu.awards.parse import (
    BASE_URL,
    normalize_country,
    normalize_partition,
    parse_amount,
    parse_feed,
    parse_listing,
    parse_project,
    url_key,
)

F = Path(__file__).parent / "fixtures" / "awards"


def read(name: str) -> bytes:
    return (F / name).read_bytes()


def test_parse_listing():
    items, last_page = parse_listing(read("listing_page0.html"))
    assert last_page == 49
    assert [i.title for i in items] == [
        "DIVA: Discrete Verifier-Guided Search for Unified Multimodal Diffusion",
        "DOLOMITE – Dns Of fLow Over sMall roughness In The fully rough regimE",
        "[EVITUBLE] ElastoVIscoplastic TUrbulence - Effect of bubBLEs and surfactant",
    ]
    assert items[0].url == BASE_URL + "/diva-discrete-verifier-guided-search-unified-multimodal-diffusion_en"
    assert items[2].url.startswith(BASE_URL + "/results/awarded-projects/")


def test_parse_listing_without_pager():
    items, last_page = parse_listing("<main><p>No results</p></main>")
    assert items == [] and last_page is None


def test_project_academic():
    p = parse_project(read("project_academic_node_hours.html"))
    assert (p.resources, p.resource_unit) == (80000, "node hours")
    assert p.partition == "MareNostrum 5 ACC"
    assert p.allocation_period == "December 2025 - June 2026"
    assert (p.pi, p.organisation, p.country) == ("Cees G.M. Snoek", "University of Amsterdam", "Netherlands")
    assert p.other_organisations == []


def test_project_team_without_pi():
    p = parse_project(read("project_team_core_hours.html"))
    assert (p.resources, p.resource_unit) == (13_000_000, "core hours")
    assert p.partition == "Karolina CPU"
    assert p.allocation_period == "1 July 2022 - 30 June 2023"
    assert (p.pi, p.organisation, p.country) == (None, "Aarhus University", "Denmark")


def test_project_company_country_normalised():
    p = parse_project(read("project_company_gpu_hours.html"))
    assert (p.resources, p.resource_unit) == (100_000, "GPU hours")
    assert p.allocation_period == "August 2026 - 12 months"
    assert (p.pi, p.organisation, p.country) == ("Mehmet Emin Buldur", "New Mind AI", "Turkey")


def test_project_several_institutions():
    html = """<main>
      <div class="ecl-fact-figures__value">1,500 <span class="ecl-fact-figures__title">Awarded Resources (in GPU hours)</span></div>
      <details class="ecl-accordion__item"><summary>Country and Research Team Institutions</summary>
        <p>Politecnico di Milano , Italy</p><p>Università di Bologna, Dipartimento di Fisica , Italy</p></details>
    </main>"""
    p = parse_project(html)
    assert p.organisation == "Politecnico di Milano"
    assert p.other_organisations == ["Università di Bologna, Dipartimento di Fisica"]
    assert p.partition is None and p.allocation_period is None


def test_project_without_facts():
    p = parse_project("<main><p>Nothing here</p></main>")
    assert p.resources is None and p.organisation is None


@pytest.mark.parametrize(
    "text, value",
    [("80000", 80000), ("100 000", 100000), ("13,000,000", 13000000), ("1.500", 1500), ("1 500 000", 1500000), ("n/a", None)],
)
def test_parse_amount(text, value):
    assert parse_amount(text) == value


def test_normalisers():
    assert normalize_partition("MareNostrum5 ACC") == "MareNostrum 5 ACC"
    assert normalize_partition("LUMI-G") == "LUMI-G"
    assert normalize_country("Türkiye") == "Turkey"
    assert normalize_country("Czechia") == "Czech Republic"
    assert normalize_country("Italy") == "Italy"


def test_parse_feed():
    feed = parse_feed(read("feed.xml"))
    assert len(feed) == 3
    entry = feed["/scaling-open-weights-hybrid-mamba-transformer-25t-tokens_en"]
    assert entry.access_mode == "AI Large Scale Access"
    assert entry.call_cut_off == "August 2026"
    assert entry.country == "Italy"
    assert entry.partition == "MareNostrum 5 ACC"
    assert entry.domain == "Engineering, Mathematics and Computer Sciences"
    assert entry.sectors == ["Language"]
    lawtech = feed["/ontology-grounded-environments-reliable-traceable-agentic-ai-turkish-legal-and-enterprise-work_en"]
    assert lawtech.sectors == ["Language", "Lawtech"]


def test_url_key_keeps_the_path():
    # two different awards can share the last segment under / and /results/awarded-projects/
    assert url_key(BASE_URL + "/results/awarded-projects/abc_en") == "/results/awarded-projects/abc_en"
    assert url_key(BASE_URL + "/abc_en") == "/abc_en"
    assert url_key("https://eurohpc-ju.europa.eu/abc_en/") == "/abc_en"


def test_country_punctuation_stripped():
    assert normalize_country("Italy;") == "Italy"
    assert normalize_country(" Italy. ") == "Italy"


def test_amount_with_unit_text():
    assert parse_amount("120 000 node hours") == 120000


def test_unit_normalised():
    from eugpu.awards.parse import normalize_unit

    assert normalize_unit("GPU-hours") == "GPU hours"
    assert normalize_unit("node-hours") == "node hours"
    assert normalize_unit("core hours") == "core hours"


def test_project_pi_org_dash_country():
    html = """<main><details class="ecl-accordion__item"><summary>Principal Investigator, Company and Country</summary>
      <p>Roberto Acerbis, WebRatio S.r.l. - Italy</p></details></main>"""
    p = parse_project(html)
    assert (p.pi, p.organisation, p.country) == ("Roberto Acerbis", "WebRatio S.r.l.", "Italy")


def test_project_semicolon_separated_institutions():
    html = """<main><details class="ecl-accordion__item"><summary>Country and Research Team Institutions</summary>
      <p>National Research Council, Italy; University of Calabria, Italy; Gran Sasso Science Institute, Italy</p></details></main>"""
    p = parse_project(html)
    assert (p.organisation, p.country) == ("National Research Council", "Italy")
    assert p.other_organisations == ["University of Calabria", "Gran Sasso Science Institute"]


def _org_page(label, line):
    return f"""<main><details class="ecl-accordion__item"><summary>{label}</summary>
      <p>{line}</p></details></main>"""


PI_LABEL = "Principal Investigator, Company and Country"


@pytest.mark.parametrize(
    "line, expected",
    [
        ("Prof Colin Raffel, Hugging Face", ("Prof Colin Raffel", "Hugging Face", None)),
        ("Tinne Tuytelaars, KU Leuven Belgium", ("Tinne Tuytelaars", "KU Leuven", "Belgium")),
        ("Finland", (None, None, "Finland")),
        ("Lindholmen Science Park AB - Sweden", (None, "Lindholmen Science Park AB", "Sweden")),
        ("Ana Silva, Universidade do Porto, Portugal", ("Ana Silva", "Universidade do Porto", "Portugal")),
    ],
)
def test_project_org_line_shapes(line, expected):
    p = parse_project(_org_page(PI_LABEL, line))
    assert (p.pi, p.organisation, p.country) == expected


def test_is_country():
    from eugpu.awards.parse import is_country

    assert is_country("Italy") and is_country("Türkiye") and is_country("Czechia")
    assert not is_country("Hugging Face") and not is_country("")


def test_country_inside_an_organisation_name_is_kept():
    p = parse_project(_org_page(PI_LABEL, "Jane Roe, Technical University of Denmark"))
    assert (p.pi, p.organisation, p.country) == ("Jane Roe", "Technical University of Denmark", None)
    p = parse_project(_org_page("Country and Research Team Institutions", "University of Cyprus, Cyprus"))
    assert (p.organisation, p.country) == ("University of Cyprus", "Cyprus")


def test_institutions_in_a_table():
    html = """<main><details class="ecl-accordion__item"><summary>Country and Research Team Institutions</summary>
      <div><table><tbody><tr><td><a href="https://x">Thermo-Calc Software AB</a>, Sweden.</td></tr></tbody></table></div>
      </details></main>"""
    p = parse_project(html)
    assert (p.organisation, p.country) == ("Thermo-Calc Software AB", "Sweden")


def test_country_aliases():
    html = """<main><details class="ecl-accordion__item"><summary>Country and Research Team Institutions</summary>
      <p>Sandvik Coromant, UK;</p><p>Ruhr-Universität Bochum, Germany.</p></details></main>"""
    p = parse_project(html)
    assert (p.pi, p.organisation, p.country) == (None, "Sandvik Coromant", "United Kingdom")
    assert p.other_organisations == ["Ruhr-Universität Bochum"]
    assert normalize_country("USA") == "United States"
    assert normalize_country("The Netherlands") == "Netherlands"


@pytest.mark.parametrize(
    "text, expected",
    [
        ("500691, 3200000", 3700691),  # FORTRESS: one amount per partition
        ("50 069; 13 200 000", 13250069),
        ("100 000 / 50 000", 150000),
        ("50,000,000", 50000000),
        ("1,000, 2,000", 3000),
        ("13 200 000", 13200000),
    ],
)
def test_amount_lists_are_added(text, expected):
    assert parse_amount(text) == expected


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("Leonardo BOOSTER", "Leonardo Booster"),
        ("Lumi G", "LUMI-G"),
        ("Lumi-G", "LUMI-G"),
        ("LUMI -G", "LUMI-G"),
        ("MN5 ACC", "MareNostrum 5 ACC"),
        ("MARENOSTRUM 5 ACC", "MareNostrum 5 ACC"),
        ("Marenostrum 5 ACCC", "MareNostrum 5 ACC"),
        ("MareNostrum5 GPP", "MareNostrum 5 GPP"),
        ("Meluxina GPU", "MeluXina GPU"),
        ("Meluxina", "MeluXina"),
        ("LUMI-C / LUMI -G", "LUMI-C / LUMI-G"),
        ("LUMI-C and LUMI-G", "LUMI-C / LUMI-G"),
        ("Karolina CPU/ Karolina GPU", "Karolina CPU / Karolina GPU"),
        ("Leonardo Booster, MareNostrum 5 GPP", "Leonardo Booster / MareNostrum 5 GPP"),
        ("Some New System", "Some New System"),
    ],
)
def test_partition_names_are_canonical(raw, expected):
    assert normalize_partition(raw) == expected


@pytest.mark.parametrize("label", ["Awarded Resources", "Allocated Resources", "Allocation Resources"])
def test_resource_label_variants(label):
    html = (f'<div class="ecl-fact-figures__value"><div class="ecl-fact-figures__title">{label} (in node hours)'
            '</div>186,484 / 3,505</div>')
    facts = parse_project(html)
    assert (facts.resources, facts.resource_unit) == (189989, "node hours")


@pytest.mark.parametrize(
    "raw, expected",
    [("GPU node hours", "node hours"), ("Node hours (GPU)", "node hours"), ("GPU-hours", "GPU hours"),
     ("GPU core hours", "core hours"), ("core-hours", "core hours"), ("TB", "TB")],
)
def test_unit_names_by_what_is_counted(raw, expected):
    from eugpu.awards.parse import normalize_unit

    assert normalize_unit(raw) == expected


def test_co_pi_name_is_not_an_organisation():
    html = """<main><details class="ecl-accordion__item"><summary>Principal Investigator(s)</summary>
      <p>Jane Doe, University of Oslo, Norway; John Roe, KTH Royal Institute of Technology, Sweden;
      Gran Sasso Science Institute, Italy</p></details></main>"""
    p = parse_project(html)
    assert (p.pi, p.organisation) == ("Jane Doe", "University of Oslo")
    assert p.other_organisations == ["KTH Royal Institute of Technology", "Gran Sasso Science Institute"]
