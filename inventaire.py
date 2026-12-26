
"""Niveau 1 : Inventaire des équipements du campus Atlas."""

import csv
import requests

from commun import DELAI, PLAN_B, VERIFIER_TLS, executer, param, planb


def jeton():
    """Demande un jeton d'authentification à Catalyst Center."""

    if PLAN_B:
        return planb("dnac_token.json")["Token"]

    r = requests.post(
        f"{param('DNAC_URL')}/dna/system/api/v1/auth/token",
        auth=(param("DNAC_USER"), param("DNAC_PASSWORD")),
        verify=VERIFIER_TLS,
        timeout=DELAI
    )

    r.raise_for_status()
    return r.json()["Token"]


def lire(chemin, token, fichier_planb):
    """Lit les données de Catalyst Center ou du plan B."""

    if PLAN_B:
        return planb(fichier_planb)["response"]

    r = requests.get(
        f"{param('DNAC_URL')}{chemin}",
        headers={
            "X-Auth-Token": token,
            "Accept": "application/json"
        },
        verify=VERIFIER_TLS,
        timeout=DELAI
    )

    r.raise_for_status()
    return r.json()["response"]


def equipements(token):
    """Récupère la liste des équipements du campus."""

    return lire(
        "/dna/intent/api/v1/network-device",
        token,
        "dnac_network_device.json"
    )


def afficher_inventaire(liste):
    """Affiche les équipements et exporte le fichier CSV."""

    entetes = ["Nom", "Adresse IP", "Modèle", "Version", "État"]

    lignes = []

    for eq in liste:
        lignes.append([
            str(eq.get("hostname") or "N/A"),
            str(eq.get("managementIpAddress") or "N/A"),
            str(eq.get("platformId") or eq.get("type") or "N/A"),
            str(eq.get("softwareVersion") or "N/A"),
            str(eq.get("reachabilityStatus") or "N/A")
        ])

    # Calcul automatique de la largeur des colonnes
    largeurs = [
        max(len(ligne[i]) for ligne in [entetes] + lignes)
        for i in range(len(entetes))
    ]

    # Affichage du tableau dans le terminal
    print(" | ".join(
        valeur.ljust(largeur)
        for valeur, largeur in zip(entetes, largeurs)
    ))

    print("-+-".join("-" * largeur for largeur in largeurs))

    for ligne in lignes:
        print(" | ".join(
            valeur.ljust(largeur)
            for valeur, largeur in zip(ligne, largeurs)
        ))

    # Export CSV compatible avec Excel
    with open(
        "inventaire.csv",
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as fichier:
        writer = csv.writer(fichier, delimiter=";")
        writer.writerow(entetes)
        writer.writerows(lignes)

    print()
    print(f"{len(liste)} équipements | fichier : inventaire.csv")


def main():
    """Exécute les opérations du niveau 1."""

    print("=" * 60)
    print("ATLAS DISTRIBUTION - INVENTAIRE RESEAU")
    print("=" * 60)

    if PLAN_B:
        print("Mode : PLAN B (données enregistrées)")
    else:
        print("Mode : SANDBOX REELLE")

    print()

    token = jeton()
    liste = equipements(token)

    afficher_inventaire(liste)


if __name__ == "__main__":
    try:
        executer(main)
    except PermissionError:
        print(
            "Impossible d'écrire inventaire.csv. "
            "Fermez le fichier dans Excel puis réessayez."
        )
        raise SystemExit(1)
