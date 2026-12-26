
"""Niveau 2 : Supervision du campus Atlas Distribution."""

from datetime import datetime
from pathlib import Path

from commun import PLAN_B, executer
from inventaire import jeton, lire, equipements


# Seuil de déclenchement des alertes
SEUIL_SANTE = 80

FICHIER_RAPPORT = "rapport_sante.md"


def sante_reseau(token):
    """Récupère les indicateurs de santé du réseau."""
    return lire(
        "/dna/intent/api/v1/network-health",
        token,
        "dnac_network_health.json"
    )


def sante_clients(token):
    """Récupère les indicateurs de santé des clients."""
    return lire(
        "/dna/intent/api/v1/client-health",
        token,
        "dnac_client_health.json"
    )


def incidents(token):
    """Récupère les incidents du campus."""
    return lire(
        "/dna/intent/api/v1/issues",
        token,
        "dnac_issues.json"
    )


def analyser_clients(donnees):
    """Extrait les catégories ALL, WIRED et WIRELESS."""
    resultat = {}

    for site in donnees:
        if site.get("siteId") != "global":
            continue

        for detail in site.get("scoreDetail", []):
            categorie = detail.get("scoreCategory", {})

            if categorie.get("scoreCategory") != "CLIENT_TYPE":
                continue

            type_client = categorie.get("value")

            if type_client in ("ALL", "WIRED", "WIRELESS"):
                resultat[type_client] = {
                    "nombre": detail.get("clientCount"),
                    "score": detail.get("scoreValue")
                }

    return resultat


def incidents_ouverts(donnees):
    """Conserve les incidents actifs et les trie par priorité."""
    priorites = {
        "P1": 1,
        "P2": 2,
        "P3": 3,
        "P4": 4
    }

    ouverts = [
        incident for incident in donnees
        if str(incident.get("status", "")).lower() == "active"
    ]

    return sorted(
        ouverts,
        key=lambda incident: priorites.get(
            incident.get("priority"), 5
        )
    )


def generer_alertes(score, liste_equipements, ouverts):
    """Détecte les trois conditions d'alerte."""
    alertes = []

    # Alerte 1 : score réseau inférieur au seuil
    if isinstance(score, (int, float)) and 0 <= score < SEUIL_SANTE:
        alertes.append(
            f"Santé du réseau à {score}, "
            f"sous le seuil de {SEUIL_SANTE}"
        )

    # Alerte 2 : équipements injoignables
    injoignables = [
        eq.get("hostname", "Inconnu")
        for eq in liste_equipements
        if str(eq.get("reachabilityStatus", "")).lower()
        == "unreachable"
    ]

    if injoignables:
        alertes.append(
            "Équipements injoignables : "
            + ", ".join(injoignables)
        )

    # Alerte 3 : incidents actifs P1 ou P2
    prioritaires = [
        incident for incident in ouverts
        if incident.get("priority") in ("P1", "P2")
    ]

    if prioritaires:
        alertes.append(
            f"{len(prioritaires)} incident(s) actif(s) "
            "de priorité P1 ou P2"
        )

    return alertes


def cellule(valeur):
    """Prépare une valeur pour un tableau Markdown."""
    if valeur is None:
        return "Non disponible"

    return str(valeur).replace("|", r"\|").replace("\n", " ")


def generer_rapport(reseau, liste_equipements, clients, ouverts):
    """Construit le rapport de supervision au format Markdown."""

    # Sélection de la mesure réseau la plus récente
    mesure = max(
        reseau,
        key=lambda element: element.get("timeinMillis") or 0,
        default={}
    )

    score = mesure.get("healthScore")

    alertes = generer_alertes(
        score, liste_equipements, ouverts
    )

    date = datetime.now().strftime("%d/%m/%Y %H:%M")
    mode = "Plan B" if PLAN_B else "Réel"

    lignes = [
        f"# État du campus Atlas : {date}",
        "",
        f"**Mode :** {mode}",
        f"**Seuil de santé :** {SEUIL_SANTE}",
        "",
        "## Alertes",
        ""
    ]

    if alertes:
        for alerte in alertes:
            lignes.append(f"- {alerte}")
    else:
        lignes.append("- Aucune alerte détectée.")

    if score is None or score == -1:
        lignes.append(
            "- Score réseau non disponible."
        )

    # Partie 2 : équipements
    lignes.extend([
        "",
        "## Équipements",
        "",
        f"- Score global : {cellule(score)}",
        f"- Nombre total : {len(liste_equipements)}",
        f"- Bonne santé : {cellule(mesure.get('goodCount'))}",
        f"- Santé moyenne : {cellule(mesure.get('fairCount'))}",
        f"- Mauvaise santé : {cellule(mesure.get('badCount'))}",
        "- Sans score de santé : " + cellule(
            mesure.get(
                "noHealthCount",
                mesure.get("unmonCount")
            )
        ),
        "",
        "| Nom | Adresse IP | Modèle | État |",
        "|---|---|---|---|"
    ])

    for eq in liste_equipements:
        lignes.append(
            f"| {cellule(eq.get('hostname'))} "
            f"| {cellule(eq.get('managementIpAddress'))} "
            f"| {cellule(eq.get('platformId'))} "
            f"| {cellule(eq.get('reachabilityStatus'))} |"
        )

    # Partie 3 : clients
    lignes.extend([
        "",
        "## Clients",
        "",
        "| Type de clients | Nombre | Score de santé |",
        "|---|---|---|"
    ])

    categories = {
        "ALL": "Tous les clients",
        "WIRED": "Clients filaires",
        "WIRELESS": "Clients sans fil"
    }

    for categorie, libelle in categories.items():
        donnees = clients.get(categorie, {})
        nombre = donnees.get("nombre")
        score_client = donnees.get("score")

        if score_client == -1:
            affichage_score = "Aucun client"
        elif score_client is None:
            affichage_score = "Non disponible"
        else:
            affichage_score = f"{score_client}/100"

        lignes.append(
            f"| {libelle} | {cellule(nombre)} "
            f"| {affichage_score} |"
        )

    # Partie 4 : incidents ouverts
    lignes.extend([
        "",
        "## Incidents ouverts",
        "",
        f"Nombre d'incidents ouverts : {len(ouverts)}",
        ""
    ])

    if ouverts:
        lignes.extend([
            "| Priorité | Incident | État |",
            "|---|---|---|"
        ])

        for incident in ouverts:
            lignes.append(
                f"| {cellule(incident.get('priority'))} "
                f"| {cellule(incident.get('name'))} "
                f"| {cellule(incident.get('status'))} |"
            )
    else:
        lignes.append("Aucun incident ouvert.")

    return "\n".join(lignes) + "\n"


def main():
    """Exécute la supervision et enregistre le rapport."""

    mode = "Plan B" if PLAN_B else "Réel"

    print("=== SUPERVISION DU CAMPUS ATLAS ===")
    print(f"Mode : {mode}")
    print(f"Seuil de santé : {SEUIL_SANTE}")
    print()

    token = None if PLAN_B else jeton()

    liste_equipements = equipements(token)
    reseau = sante_reseau(token)
    clients = analyser_clients(sante_clients(token))
    ouverts = incidents_ouverts(incidents(token))

    rapport = generer_rapport(
        reseau,
        liste_equipements,
        clients,
        ouverts
    )

    try:
        Path(FICHIER_RAPPORT).write_text(
            rapport,
            encoding="utf-8"
        )
    except PermissionError:
        print(
            "Impossible d'écrire le rapport. "
            "Vérifiez les droits d'accès au fichier."
        )
        return

    print(rapport)
    print(f"Rapport généré : {FICHIER_RAPPORT}")


if __name__ == "__main__":
    executer(main)
