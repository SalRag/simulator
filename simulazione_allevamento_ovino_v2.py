import random
from typing import Dict, Tuple

# ---- Scenari di input ----

SCENARI = {
    "piccolo": {
        "min_pecore_latte": 20,  "max_pecore_latte": 40,
        "min_pecore_lana":  15,  "max_pecore_lana":  30,
        "min_agnelli":      25,  "max_agnelli":      50,
    },
    "medio": {
        "min_pecore_latte": 60,  "max_pecore_latte": 120,
        "min_pecore_lana":  50,  "max_pecore_lana":  100,
        "min_agnelli":      80,  "max_agnelli":      160,
    },
    "grande": {
        "min_pecore_latte": 200, "max_pecore_latte": 400,
        "min_pecore_lana":  150, "max_pecore_lana":  300,
        "min_agnelli":      250, "max_agnelli":      500,
    },
}

RISORSE_PER_SCENARIO = {
    "piccolo": {"mangime_kg": 120.0, "ore_personale": 16.0, "ore_veterinario": 3.0},
    "medio":   {"mangime_kg": 350.0, "ore_personale": 40.0, "ore_veterinario": 6.0},
    "grande":  {"mangime_kg": 900.0, "ore_personale": 96.0, "ore_veterinario": 12.0},
}


def genera_composizione_gregge(scenario: str) -> Dict:
    """Genera una composizione casuale del gregge entro i limiti dello scenario scelto."""
    limiti = SCENARI[scenario]
    return {
        "pecore_da_latte": random.randint(limiti["min_pecore_latte"], limiti["max_pecore_latte"]),
        "pecore_da_lana":  random.randint(limiti["min_pecore_lana"],  limiti["max_pecore_lana"]),
        "agnelli":         random.randint(limiti["min_agnelli"],       limiti["max_agnelli"]),
    }


def configura_parametri_latte() -> Dict:
    """Restituisce i parametri produttivi per il ciclo lattiero."""
    return {
        "litri_per_capo_al_giorno":   1.8,  # produzione media giornaliera per pecora (litri)
        "giorni_allattamento":          45,  # fase di allattamento prima dell'inizio mungitura
        "giorni_mungitura":            150,  # durata della stagione di mungitura
        "giorni_asciutta":              60,  # periodo di asciutta obbligatorio prima del parto successivo
        "ore_personale_per_capo":     0.08,  # ore di lavoro per pecora al giorno durante la mungitura
        "quota_mangime_per_capo_kg":   1.2,  # mangime giornaliero per pecora da latte (kg)
        "giorni_intervento_vet":         7,  # giorni di presenza veterinaria concentrata al parto
        "ore_vet_per_capo_parto":     0.12,  # ore veterinario totali per pecora nell'arco del parto
    }


def configura_parametri_lana() -> Dict:
    """Restituisce i parametri produttivi per la tosatura."""
    return {
        "kg_lana_per_capo":          3.5,  # resa di lana per capo per tosatura (kg)
        "ore_tosatura_per_capo":     0.5,  # ore di lavoro per tosare un capo
        "quota_mangime_per_capo_kg": 0.9,  # mangime giornaliero per pecora da lana (kg)
    }


def configura_parametri_carne() -> Dict:
    """Restituisce i parametri produttivi per il ciclo di ingrasso e macellazione degli agnelli."""
    return {
        "kg_carne_per_agnello":             12.0,  # peso medio della carcassa per agnello (kg)
        "giorni_ingrasso":                    90,  # durata del periodo di ingrasso
        "quota_mangime_ingrasso_kg":         1.5,  # mangime giornaliero per agnello in ingrasso (kg)
        "ore_macellazione_per_capo":         0.3,  # ore di lavoro per la macellazione di un agnello
        "ore_vet_pre_macellazione_per_capo": 0.05, # ore veterinario per agnello prima della macellazione
    }


def configura_risorse_azienda(scenario: str) -> Dict:
    """Restituisce i limiti giornalieri delle risorse aziendali, calibrati sullo scenario."""
    return dict(RISORSE_PER_SCENARIO[scenario])


# ---- Allocazione risorse ----

def calcola_collo_di_bottiglia(
    fabbisogno_giornaliero: Dict, disponibile: Dict
) -> Tuple[float, Dict]:
    """
    Confronta il fabbisogno giornaliero di risorse con la disponibilita' effettiva.
    Restituisce il coefficiente di resa (1.0 = nessun vincolo) e i dettagli del collo di bottiglia.
    """
    coeff = 1.0
    dettagli = {}
    for risorsa, richiesto in fabbisogno_giornaliero.items():
        if richiesto <= 0:
            continue
        cap = disponibile.get(risorsa, 0.0)
        if cap < richiesto:
            copertura = cap / richiesto
            dettagli[risorsa] = {
                "richiesto":    round(richiesto, 2),
                "disponibile":  round(cap, 2),
                "copertura_pct": round(copertura * 100, 1),
            }
            coeff = min(coeff, copertura)
    return coeff, dettagli


# ---- Sequenza 1: Ciclo lattiero ----

def calcola_ciclo_lattiero(gregge: Dict, params: Dict, risorse: Dict) -> Dict:
    """
    Simula il ciclo lattiero completo: parto, stagione di mungitura, asciutta.
    La disponibilita' del veterinario vincola la fase di parto; personale e mangime vincolano la mungitura.
    """
    n = gregge["pecore_da_latte"]

    # Ore veterinario distribuite sull'arco dei giorni di intervento al parto
    ore_vet_parto_giorno = (n * params["ore_vet_per_capo_parto"]) / params["giorni_intervento_vet"]
    coeff_parto, collo_parto = calcola_collo_di_bottiglia(
        {"ore_veterinario": ore_vet_parto_giorno}, risorse
    )
    giorni_allattamento_effettivi = round(params["giorni_allattamento"] / max(coeff_parto, 0.01))

    # Fabbisogno giornaliero durante la mungitura: personale e mangime
    fabbisogno_mungitura = {
        "ore_personale": n * params["ore_personale_per_capo"],
        "mangime_kg":    n * params["quota_mangime_per_capo_kg"],
    }
    coeff_mungitura, collo_mungitura = calcola_collo_di_bottiglia(fabbisogno_mungitura, risorse)
    giorni_mungitura_effettivi = round(params["giorni_mungitura"] / max(coeff_mungitura, 0.01))

    litri_totali = n * params["litri_per_capo_al_giorno"] * giorni_mungitura_effettivi

    colli = {}
    if collo_parto:
        colli["parto"] = collo_parto
    if collo_mungitura:
        colli["mungitura"] = collo_mungitura

    return {
        "prodotto": "Latte ovino",
        "unita": "litri",
        "quantita_prodotta": round(litri_totali, 1),
        "giorni_allattamento_effettivi": giorni_allattamento_effettivi,
        "giorni_mungitura_effettivi": giorni_mungitura_effettivi,
        "giorni_asciutta": params["giorni_asciutta"],
        "giorni_totali_ciclo": (
            giorni_allattamento_effettivi
            + giorni_mungitura_effettivi
            + params["giorni_asciutta"]
        ),
        "colli_di_bottiglia": colli,
    }


# ---- Sequenza 2a: Lana ----

def calcola_produzione_lana(gregge: Dict, params: Dict, risorse_nette: Dict) -> Dict:
    """
    Simula la tosatura del gregge da lana.
    Utilizza le risorse nette (al netto dell'impegno del ciclo lattiero) per determinare la capacita' giornaliera.
    """
    n = gregge["pecore_da_lana"]

    ore_disponibili = risorse_nette.get("ore_personale", 0.0)
    capi_per_giorno = max(1, int(ore_disponibili / params["ore_tosatura_per_capo"]))
    giorni_tosatura = -(-n // capi_per_giorno)  # divisione con arrotondamento positivo

    fabbisogno_mangime = {"mangime_kg": n * params["quota_mangime_per_capo_kg"]}
    coeff_mangime, collo_mangime = calcola_collo_di_bottiglia(fabbisogno_mangime, risorse_nette)

    # Se il mangime è insufficiente, la tosatura si allunga proporzionalmente
    giorni_tosatura_effettivi = round(giorni_tosatura / max(coeff_mangime, 0.01))

    kg_totali = n * params["kg_lana_per_capo"]

    return {
        "prodotto": "Lana",
        "unita": "kg",
        "quantita_prodotta": round(kg_totali, 1),
        "capi_tosati_per_giorno": capi_per_giorno,
        "giorni_totali_tosatura": giorni_tosatura_effettivi,
        "colli_di_bottiglia": collo_mangime if collo_mangime else {},
    }


# ---- Sequenza 2b: Carne ----

def calcola_ciclo_carne(gregge: Dict, params: Dict, risorse_nette: Dict) -> Dict:
    """
    Simula il ciclo di ingrasso e macellazione degli agnelli.
    Il mangime limita la capacita' di ingrasso; personale e veterinario limitano la macellazione giornaliera.
    """
    n = gregge["agnelli"]

    # Il mangime e' il vincolo principale durante l'ingrasso
    fabbisogno_ingrasso = {"mangime_kg": n * params["quota_mangime_ingrasso_kg"]}
    coeff_ingrasso, collo_ingrasso = calcola_collo_di_bottiglia(fabbisogno_ingrasso, risorse_nette)
    giorni_ingrasso_effettivi = round(params["giorni_ingrasso"] / max(coeff_ingrasso, 0.01))

    # Personale e veterinario determinano quanti agnelli si possono macellare al giorno
    ore_pers = risorse_nette.get("ore_personale", 0.0)
    ore_vet  = risorse_nette.get("ore_veterinario", 0.0)
    capi_da_pers = int(ore_pers / params["ore_macellazione_per_capo"]) if params["ore_macellazione_per_capo"] > 0 else n
    capi_da_vet  = int(ore_vet  / params["ore_vet_pre_macellazione_per_capo"]) if params["ore_vet_pre_macellazione_per_capo"] > 0 else n
    capi_macellati_per_giorno = max(1, min(capi_da_pers, capi_da_vet))
    giorni_macellazione = -(-n // capi_macellati_per_giorno)

    colli = {}
    if collo_ingrasso:
        colli["ingrasso"] = collo_ingrasso

    kg_totali = n * params["kg_carne_per_agnello"]

    return {
        "prodotto": "Carne (agnelli)",
        "unita": "kg",
        "quantita_prodotta": round(kg_totali, 1),
        "giorni_ingrasso_effettivi": giorni_ingrasso_effettivi,
        "capi_macellati_per_giorno": capi_macellati_per_giorno,
        "giorni_macellazione": giorni_macellazione,
        "giorni_totali_ciclo": giorni_ingrasso_effettivi + giorni_macellazione,
        "colli_di_bottiglia": colli,
    }


# ---- Stampa ----

def _stampa_colli(colli: Dict) -> None:
    if not colli:
        return
    print("  Colli di bottiglia:")
    for fase, dettagli in colli.items():
        for risorsa, valori in dettagli.items():
            print(
                f"    [{fase}] {risorsa}: richiesti {valori['richiesto']}, "
                f"disponibili {valori['disponibile']} "
                f"(copertura {valori['copertura_pct']}%)"
            )


def stampa_risultati(gregge: Dict, risultati: Dict, scenario: str) -> None:
    print("=" * 62)
    print("  SIMULAZIONE AZIENDA DI ALLEVAMENTO OVINO")
    print(f"  Scenario: {scenario.upper()}")
    print("=" * 62)
    print()
    print("Composizione del gregge (generata casualmente):")
    print(f"  Pecore da latte  : {gregge['pecore_da_latte']} capi")
    print(f"  Pecore da lana   : {gregge['pecore_da_lana']} capi")
    print(f"  Agnelli (ingrasso): {gregge['agnelli']} capi")
    print()

    r = risultati["latte"]
    print("--- LATTE OVINO  [Sequenza 1: ciclo lattiero] ---")
    print(f"  Quantita' prodotta      : {r['quantita_prodotta']} litri")
    print(f"  Allattamento (effettivo): {r['giorni_allattamento_effettivi']} giorni")
    print(f"  Mungitura (effettiva)   : {r['giorni_mungitura_effettivi']} giorni")
    print(f"  Asciutta                : {r['giorni_asciutta']} giorni")
    print(f"  Totale ciclo            : {r['giorni_totali_ciclo']} giorni")
    _stampa_colli(r["colli_di_bottiglia"])
    print()

    r = risultati["lana"]
    print("--- LANA  [Sequenza 2a: tosatura] ---")
    print(f"  Quantita' prodotta   : {r['quantita_prodotta']} kg")
    print(f"  Capi tosati al giorno: {r['capi_tosati_per_giorno']}")
    print(f"  Giorni di tosatura   : {r['giorni_totali_tosatura']}")
    _stampa_colli(r["colli_di_bottiglia"])
    print()

    r = risultati["carne"]
    print("--- CARNE AGNELLI  [Sequenza 2b: ingrasso e macellazione] ---")
    print(f"  Quantita' prodotta       : {r['quantita_prodotta']} kg")
    print(f"  Ingrasso (effettivo)     : {r['giorni_ingrasso_effettivi']} giorni")
    print(f"  Agnelli macellati/giorno : {r['capi_macellati_per_giorno']}")
    print(f"  Giorni macellazione      : {r['giorni_macellazione']}")
    print(f"  Totale ciclo             : {r['giorni_totali_ciclo']} giorni")
    _stampa_colli(r["colli_di_bottiglia"])
    print()

    print("=" * 62)


# ---- Orchestrazione ----

def simula_stagione_produttiva(scenario: str) -> None:
    """
    Esegue la simulazione produttiva annuale dell'azienda ovina.
    Le due sequenze produttive condividono personale, mangime e supporto veterinario.
    La sequenza 1 (ciclo lattiero) ha priorita' sulle risorse; la sequenza 2 (tosatura e ingrasso)
    opera sulle risorse residue.
    """
    gregge  = genera_composizione_gregge(scenario)
    risorse = configura_risorse_azienda(scenario)

    params_latte = configura_parametri_latte()
    params_lana  = configura_parametri_lana()
    params_carne = configura_parametri_carne()

    # Sequenza 1: ciclo lattiero
    risultato_latte = calcola_ciclo_lattiero(gregge, params_latte, risorse)

    # Quota di risorse impegnata quotidianamente dal ciclo lattiero
    ore_impegnate_mungitura  = gregge["pecore_da_latte"] * params_latte["ore_personale_per_capo"]
    mangime_impegnato_latte  = gregge["pecore_da_latte"] * params_latte["quota_mangime_per_capo_kg"]

    # Risorse nette disponibili per la sequenza 2 (tosatura e ingrasso)
    risorse_nette = {
        "ore_personale":  max(0.0, risorse["ore_personale"] - ore_impegnate_mungitura),
        "mangime_kg":     max(0.0, risorse["mangime_kg"]    - mangime_impegnato_latte),
        "ore_veterinario": risorse["ore_veterinario"],
    }

    # Sequenza 2a: tosatura
    risultato_lana = calcola_produzione_lana(gregge, params_lana, risorse_nette)

    # Sequenza 2b: ingrasso e macellazione
    risultato_carne = calcola_ciclo_carne(gregge, params_carne, risorse_nette)

    risultati = {
        "latte": risultato_latte,
        "lana":  risultato_lana,
        "carne": risultato_carne,
    }

    stampa_risultati(gregge, risultati, scenario)


if __name__ == "__main__":
    scenario_scelto = "medio"  # opzioni: "piccolo", "medio", "grande"
    simula_stagione_produttiva(scenario_scelto)