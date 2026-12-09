import pytest

from eugpu.awards.orgs import OrgTypesError, classify_org, load_overrides


@pytest.mark.parametrize(
    "name, expected",
    [
        ("Domyn S.p.A.", "company"),
        ("iGenius S.r.l.", "company"),
        ("Example GmbH", "company"),
        ("Mistral AI SAS", "company"),
        ("Aleph Alpha Research GmbH", "company"),
        ("Example Ltd", "company"),
        ("Example B.V.", "company"),
        ("Silo AI Oy", "company"),
        ("University of Amsterdam", "university"),
        ("Università di Bologna", "university"),
        ("Politecnico di Milano", "university"),
        ("Technische Universität München", "university"),
        ("Consiglio Nazionale delle Ricerche", "research-centre"),
        ("Max Planck Institute for Intelligent Systems", "research-centre"),
        ("Fondazione Bruno Kessler", "research-centre"),
        ("Barcelona Supercomputing Center", "research-centre"),
        ("TU Delft", "university"),
        ("KU Leuven", "university"),
        ("INSA Rennes", "university"),
        ("Joint Research Centre European Commission", "research-centre"),
        ("Universidade do Porto", "university"),
        ("Scuola Internazionale Superiore di Studi Avanzati", "university"),
        ("Austrian Academy of Sciences", "research-centre"),
        ("Italian Research Council", "research-centre"),
        ("Telefónica Innovación Digital S.L", "company"),
        ("Geodeticca Vision s.r.o.", "company"),
        ("Bitnet Bilişim Hizmetleri AŞ", "company"),
        ("Khenda Teknoloji Anonim Şirketi", "company"),
        ("FairMind S.r.l. Società Benefit", "company"),
        ("Rejuvenage Kft.", "company"),
        ("Unbabel Lda", "company"),
        ("NVIDIA Corporation", "company"),
        ("UCLouvain", "university"),
        ("Commissariat à l'énergie atomique et aux énergies alternatives", "research-centre"),
        ("INAF - Osservatorio Astronomico di trieste", "research-centre"),
        ("IRCCS Ospedale Casa Sollievo della Sofferenza", "research-centre"),
        ("European Commission (Directorate-General for Translation)", "public"),
        ("National Library of Sweden", "public"),
        ("AI4SEC OÜ", "company"),
        ("Valka AI s.r.o", "company"),
        ("LMU Munich", "university"),
        ("Ecole Centrale de Lyon", "university"),
        ("New Mind AI", "unknown"),
        ("", "unknown"),
    ],
)
def test_heuristics(name, expected):
    assert classify_org(name, {}) == expected


def test_override_wins():
    assert classify_org("New Mind AI", {"New Mind AI": "startup"}) == "startup"
    assert classify_org("University of Amsterdam", {"University of Amsterdam": "public"}) == "public"


def test_load_overrides(tmp_path):
    path = tmp_path / "org_types.csv"
    path.write_text("organisation,org_type\nNew Mind AI,startup\nDomyn S.p.A.,company\n", encoding="utf-8")
    assert load_overrides(path) == {"New Mind AI": "startup", "Domyn S.p.A.": "company"}


def test_load_overrides_missing_file(tmp_path):
    assert load_overrides(tmp_path / "none.csv") == {}


def test_load_overrides_rejects_bad_type(tmp_path):
    path = tmp_path / "org_types.csv"
    path.write_text("organisation,org_type\nX,giant\n", encoding="utf-8")
    with pytest.raises(OrgTypesError, match="giant"):
        load_overrides(path)
