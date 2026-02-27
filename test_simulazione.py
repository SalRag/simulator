"""
Test per la simulazione dell'azienda di allevamento ovino.
Eseguire con: python test_simulazione.py
"""

from simulazione_allevamento_ovino_v2 import (
    SCENARI,
    calcola_collo_di_bottiglia,
    calcola_ciclo_lattiero,
    calcola_produzione_lana,
    calcola_ciclo_carne,
    configura_parametri_latte,
    configura_parametri_lana,
    configura_parametri_carne,
    configura_risorse_azienda,
)


# ---- Test: calcola_collo_di_bottiglia ----

def _test_collo_di_bottiglia_nessun_vincolo() -> None:
    """Se le risorse bastano, il coefficiente deve essere 1.0 e i dettagli vuoti."""
    fabbisogno  = {"mangime_kg": 50.0, "ore_personale": 8.0}
    disponibile = {"mangime_kg": 100.0, "ore_personale": 16.0}
    coeff, dettagli = calcola_collo_di_bottiglia(fabbisogno, disponibile)
    assert coeff == 1.0, f"Atteso 1.0, ottenuto {coeff}"
    assert dettagli == {}, f"Attesi dettagli vuoti, ottenuto {dettagli}"
    print("  [OK] nessun collo di bottiglia quando le risorse bastano")



# ---- Test: calcola_ciclo_lattiero ----

def _test_ciclo_lattiero_senza_vincoli() -> None:
    """Senza colli di bottiglia i giorni effettivi coincidono con quelli nominali."""
    gregge  = {"pecore_da_latte": 10}
    params  = configura_parametri_latte()
    risorse = {"mangime_kg": 9999.0, "ore_personale": 9999.0, "ore_veterinario": 9999.0}
    r = calcola_ciclo_lattiero(gregge, params, risorse)
    assert r["giorni_allattamento_effettivi"] == params["giorni_allattamento"], \
        f"Allattamento: atteso {params['giorni_allattamento']}, ottenuto {r['giorni_allattamento_effettivi']}"
    assert r["giorni_mungitura_effettivi"] == params["giorni_mungitura"], \
        f"Mungitura: atteso {params['giorni_mungitura']}, ottenuto {r['giorni_mungitura_effettivi']}"
    assert r["colli_di_bottiglia"] == {}
    print("  [OK] ciclo lattiero senza vincoli: giorni nominali rispettati")


def _test_ciclo_lattiero_con_vincolo_veterinario() -> None:
    """Con veterinario scarso l'allattamento si allunga."""
    gregge  = {"pecore_da_latte": 100}
    params  = configura_parametri_latte()
    ore_vet_necessarie = (100 * params["ore_vet_per_capo_parto"]) / params["giorni_intervento_vet"]
    risorse = {
        "mangime_kg":      9999.0,
        "ore_personale":   9999.0,
        "ore_veterinario": ore_vet_necessarie * 0.5,
    }
    r = calcola_ciclo_lattiero(gregge, params, risorse)
    assert r["giorni_allattamento_effettivi"] > params["giorni_allattamento"], \
        "Atteso allungamento dell'allattamento con veterinario scarso"
    assert "parto" in r["colli_di_bottiglia"]
    print("  [OK] ciclo lattiero: veterinario scarso allunga l'allattamento")




# ---- Test: calcola_produzione_lana ----

def _test_produzione_lana_senza_vincoli() -> None:
    """Senza vincoli di mangime i giorni di tosatura dipendono solo dal personale."""
    gregge        = {"pecore_da_lana": 50}
    params        = configura_parametri_lana()
    risorse_nette = {"ore_personale": 9999.0, "mangime_kg": 9999.0, "ore_veterinario": 9999.0}
    r = calcola_produzione_lana(gregge, params, risorse_nette)
    assert r["colli_di_bottiglia"] == {}
    assert r["giorni_totali_tosatura"] == 1
    assert r["quantita_prodotta"] == round(50 * params["kg_lana_per_capo"], 1)
    print("  [OK] produzione lana senza vincoli: giorni e quantita' corretti")


def _test_produzione_lana_con_vincolo_mangime() -> None:
    """Con mangime scarso i giorni di tosatura si allungano."""
    gregge            = {"pecore_da_lana": 50}
    params            = configura_parametri_lana()
    mangime_necessario = 50 * params["quota_mangime_per_capo_kg"]
    risorse_scarse    = {"ore_personale": 9999.0, "mangime_kg": mangime_necessario * 0.5, "ore_veterinario": 9999.0}
    risorse_normali   = {"ore_personale": 9999.0, "mangime_kg": 9999.0,                   "ore_veterinario": 9999.0}
    r_scarso  = calcola_produzione_lana(gregge, params, risorse_scarse)
    r_normale = calcola_produzione_lana(gregge, params, risorse_normali)
    assert r_scarso["giorni_totali_tosatura"] > r_normale["giorni_totali_tosatura"], \
        "Atteso allungamento tosatura con mangime scarso"
    assert r_scarso["colli_di_bottiglia"] != {}
    print("  [OK] produzione lana: mangime scarso allunga la tosatura")


# ---- Test: calcola_ciclo_carne ----

def _test_ciclo_carne_senza_vincoli() -> None:
    """Senza vincoli i giorni di ingrasso coincidono con quelli nominali."""
    gregge        = {"agnelli": 80}
    params        = configura_parametri_carne()
    risorse_nette = {"mangime_kg": 9999.0, "ore_personale": 9999.0, "ore_veterinario": 9999.0}
    r = calcola_ciclo_carne(gregge, params, risorse_nette)
    assert r["giorni_ingrasso_effettivi"] == params["giorni_ingrasso"], \
        f"Atteso {params['giorni_ingrasso']}, ottenuto {r['giorni_ingrasso_effettivi']}"
    assert r["colli_di_bottiglia"] == {}
    print("  [OK] ciclo carne senza vincoli: giorni nominali rispettati")


def _test_ciclo_carne_con_vincolo_mangime() -> None:
    """Con mangime scarso l'ingrasso si allunga proporzionalmente."""
    gregge             = {"agnelli": 100}
    params             = configura_parametri_carne()
    mangime_necessario = 100 * params["quota_mangime_ingrasso_kg"]
    risorse_nette      = {"mangime_kg": mangime_necessario * 0.5, "ore_personale": 9999.0, "ore_veterinario": 9999.0}
    r = calcola_ciclo_carne(gregge, params, risorse_nette)
    assert r["giorni_ingrasso_effettivi"] > params["giorni_ingrasso"], \
        "Atteso allungamento ingrasso con mangime scarso"
    assert "ingrasso" in r["colli_di_bottiglia"]
    print("  [OK] ciclo carne: mangime scarso allunga l'ingrasso")


# ---- Test: scenari estremi ----

def _test_scenari_estremi_piccolo() -> None:
    """Scenario piccolo ai valori minimi: nessun crash, output coerenti."""
    gregge = {
        "pecore_da_latte": SCENARI["piccolo"]["min_pecore_latte"],
        "pecore_da_lana":  SCENARI["piccolo"]["min_pecore_lana"],
        "agnelli":         SCENARI["piccolo"]["min_agnelli"],
    }
    risorse = configura_risorse_azienda("piccolo")
    r = calcola_ciclo_lattiero(gregge, configura_parametri_latte(), risorse)
    assert r["quantita_prodotta"] >= 0
    assert r["giorni_totali_ciclo"] > 0
    print("  [OK] scenario piccolo ai valori minimi: output validi")


def _test_scenari_estremi_grande() -> None:
    """Scenario grande ai valori massimi: le risorse nette non diventano negative."""
    gregge = {
        "pecore_da_latte": SCENARI["grande"]["max_pecore_latte"],
        "pecore_da_lana":  SCENARI["grande"]["max_pecore_lana"],
        "agnelli":         SCENARI["grande"]["max_agnelli"],
    }
    params_latte  = configura_parametri_latte()
    risorse       = configura_risorse_azienda("grande")
    ore_imp       = gregge["pecore_da_latte"] * params_latte["ore_personale_per_capo"]
    mang_imp      = gregge["pecore_da_latte"] * params_latte["quota_mangime_per_capo_kg"]
    risorse_nette = {
        "ore_personale":   max(0.0, risorse["ore_personale"] - ore_imp),
        "mangime_kg":      max(0.0, risorse["mangime_kg"]    - mang_imp),
        "ore_veterinario": risorse["ore_veterinario"],
    }
    assert risorse_nette["ore_personale"] >= 0.0
    assert risorse_nette["mangime_kg"]    >= 0.0
    r_lana  = calcola_produzione_lana(gregge, configura_parametri_lana(), risorse_nette)
    r_carne = calcola_ciclo_carne(gregge, configura_parametri_carne(), risorse_nette)
    assert r_lana["quantita_prodotta"]  >= 0
    assert r_carne["quantita_prodotta"] >= 0
    print("  [OK] scenario grande ai valori massimi: risorse nette non negative, output validi")


# ---- Runner ----

def esegui_test() -> None:
    """Esegue tutti i test e stampa un riepilogo finale."""
    print("=" * 62)
    print("  ESECUZIONE TEST")
    print("=" * 62)
    test = [
        _test_collo_di_bottiglia_nessun_vincolo,
        _test_ciclo_lattiero_senza_vincoli,
        _test_ciclo_lattiero_con_vincolo_veterinario,
        _test_produzione_lana_senza_vincoli,
        _test_produzione_lana_con_vincolo_mangime,
        _test_ciclo_carne_senza_vincoli,
        _test_ciclo_carne_con_vincolo_mangime,
        _test_scenari_estremi_piccolo,
        _test_scenari_estremi_grande,
    ]
    falliti = 0
    for t in test:
        try:
            t()
        except AssertionError as e:
            print(f"  [FAIL] {t.__name__}: {e}")
            falliti += 1
        except Exception as e:
            print(f"  [ERROR] {t.__name__}: {e}")
            falliti += 1
    print("=" * 62)
    if falliti == 0:
        print(f"  Tutti i {len(test)} test superati.")
    else:
        print(f"  {falliti}/{len(test)} test falliti.")
    print("=" * 62)


if __name__ == "__main__":
    esegui_test()