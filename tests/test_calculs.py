"""Tests sans clé API ni rapport PDF : le contrôle des chiffres lus par l'IA et les calculs de valorisation."""
import json, pathlib, sys
import pytest

RACINE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "analyste"))
from calculer import dcf, evaluer, wacc
from lire import en_nombre, verifier
from rediger import controler

SOCIETES = ["lvmh-2025", "hermes-2025", "danone-2025"]


def lecture(*candidats):
    return {"postes": {"ventes": {"2025": [{"valeur": v, "page": p} for v, p in candidats]}}}


def test_nombres_du_rapport():
    assert en_nombre("84 683") == 84683
    assert en_nombre("(1 065)") == -1065
    assert en_nombre("17,55") == 17.55


def test_un_chiffre_present_sur_sa_page_est_garde():
    verifie, rejete = verifier(lecture(("80 807", 338)), {338: "Ventes\n80 807\n84 683"})
    assert verifie["ventes"]["2025"] == {"valeur": 80807.0, "page": 338}
    assert rejete == []


@pytest.mark.parametrize("valeur, page", [("99 999", 338), ("80 807", 12), ("80", 338)])
def test_un_chiffre_invente_mal_situe_ou_tronque_est_rejete(valeur, page):
    verifie, rejete = verifier(lecture((valeur, page)), {338: "Ventes\n80 807", 12: "Sommaire"})
    assert verifie == {} and len(rejete) == 1


def test_deux_valeurs_contradictoires_sont_ecartees():
    verifie, rejete = verifier(lecture(("80 807", 338), ("84 683", 338)), {338: "80 807\n84 683"})
    assert verifie == {} and "contradictoires" in rejete[0]


def test_un_nombre_absent_des_donnees_est_signale_dans_le_texte():
    assert controler("Les ventes atteignent 80,8 Md€.", [80807.0]) == []
    assert controler("Les ventes atteignent 95,2 Md€.", [80807.0]) == [95.2]


def test_dcf_flux_constant():
    # 100 par an sans croissance, actualisé à 10 % : une rente perpétuelle vaut 100 / 0,10 = 1 000
    ve, _ = dcf([{"fcf": 100.0}] * 5, 10, 0)
    assert ve == pytest.approx(1000)


def test_wacc_sans_dette_egale_le_cout_des_fonds_propres():
    h = {"wacc": {"taux_sans_risque_pct": 3, "beta": 1.2, "prime_risque_marche_pct": 5, "spread_dette_pct": 1},
         "projection": {"taux_impot_pct": 25}}
    w, ke, kd = wacc(h, 0)
    assert (w, ke, kd) == (pytest.approx(9), pytest.approx(9), pytest.approx(3))


@pytest.mark.parametrize("societe", SOCIETES)
def test_la_valorisation_publiee_se_recalcule(societe):
    v = json.loads((RACINE / "rapports" / societe / "valorisation.json").read_text())
    e = evaluer(v["hypotheses"], v["historique"][v["annee_de_base"]], v["nb_actions_m"], v["interets_minoritaires"],
                v["cours"], v["poids_dette"])
    assert e["prix_par_action"] == pytest.approx(v["dcf"]["prix_par_action"])
    assert e["croissance_implicite_dans_le_cours_pct"] == pytest.approx(v["dcf"]["croissance_implicite_dans_le_cours_pct"], abs=1e-6)


@pytest.mark.parametrize("societe", SOCIETES)
def test_le_recoupement_officiel_publie_est_complet(societe):
    r = json.loads((RACINE / "rapports" / societe / "recoupement.json").read_text())
    assert r["nb_compares"] == r["nb_concordants"] > 0
