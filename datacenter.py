
"""Niveau 4 : automatisation du datacenter Cisco ACI."""

import argparse
import json
import requests

from commun import (
    DELAI,
    PLAN_B,
    VERIFIER_TLS,
    ETUDIANT,
    DOSSIER,
    executer,
    param,
    planb,
    numero_etudiant,
)


# ============================================================
# Parametres du tenant
# ============================================================

TENANT = f"Atlas-{ETUDIANT}"
SUBNET = f"10.{100 + numero_etudiant()}.1.1/24"

FICHIER_SIMULATION = DOSSIER / f".aci_simulation_{ETUDIANT}.json"


def objet(classe, attributs, enfants=None):
    """Construit un objet du modele ACI."""
    contenu = {"attributes": attributs}

    if enfants is not None:
        contenu["children"] = enfants

    return {classe: contenu}


def url(chemin):
    return param("APIC_URL").rstrip("/") + chemin


def controler_reponse(r):
    """Controle le statut HTTP et les erreurs APIC."""
    r.raise_for_status()
    donnees = r.json()

    for element in donnees.get("imdata", []):
        if "error" in element:
            erreur = element["error"]["attributes"]
            raise SystemExit(
                f"Erreur APIC : {erreur.get('text', erreur)}"
            )

    return donnees


# ============================================================
# Gestion du Plan B
# ============================================================

def tenant_simule_present():
    if not FICHIER_SIMULATION.exists():
        return False

    donnees = json.loads(
        FICHIER_SIMULATION.read_text(encoding="utf-8")
    )

    return donnees.get("present", False)


def enregistrer_etat(present):
    FICHIER_SIMULATION.write_text(
        json.dumps({"present": present}),
        encoding="utf-8",
    )


# ============================================================
# 1. Authentification APIC
# ============================================================

def connexion():
    """Ouvre une session et conserve le cookie APIC."""

    s = requests.Session()
    s.verify = VERIFIER_TLS

    if PLAN_B:
        donnees = planb("aci_login.json")
        token = donnees["imdata"][0]["aaaLogin"]["attributes"]["token"]
        s.cookies.set("APIC-cookie", token)

        print("Authentification APIC simulee : OK")
        return s

    corps = {
        "aaaUser": {
            "attributes": {
                "name": param("APIC_USER"),
                "pwd": param("APIC_PASSWORD"),
            }
        }
    }

    r = s.post(
        url("/api/aaaLogin.json"),
        json=corps,
        timeout=DELAI,
    )

    donnees = controler_reponse(r)

    token = donnees["imdata"][0]["aaaLogin"]["attributes"]["token"]

    s.cookies.set("APIC-cookie", token)

    print(f"Authentification APIC : HTTP {r.status_code}")
    return s


# ============================================================
# 2. Liste des tenants
# ============================================================

def lister_tenants(s):
    """Affiche les tenants disponibles."""

    if PLAN_B:
        donnees = planb("aci_tenants.json")

        tenants = [
            element for element in donnees["imdata"]
            if element["fvTenant"]["attributes"]["name"] != "Atlas-E07"
        ]

        if tenant_simule_present():
            tenants.append(
                objet("fvTenant", {
                    "name": TENANT,
                    "dn": f"uni/tn-{TENANT}",
                    "descr": f"Projet NetOps, etudiant {ETUDIANT}",
                })
            )

    else:
        r = s.get(
            url("/api/class/fvTenant.json"),
            timeout=DELAI,
        )

        tenants = controler_reponse(r)["imdata"]

    print("\n=== LISTE DES TENANTS ===")

    for element in tenants:
        attributs = element["fvTenant"]["attributes"]
        print(f"- {attributs['name']}")

    print(f"\nNombre de tenants : {len(tenants)}")

    return tenants


# ============================================================
# 3. Construction du modele JSON
# ============================================================

def modele_tenant():
    """Construit l'architecture complete du tenant."""

    vrf = objet("fvCtx", {
        "name": "vrf-prod"
    })

    bd = objet(
        "fvBD",
        {"name": "bd-boutique"},
        [
            objet("fvRsCtx", {
                "tnFvCtxName": "vrf-prod"
            }),
            objet("fvSubnet", {
                "ip": SUBNET
            }),
        ],
    )

    filtre = objet(
        "vzFilter",
        {"name": "postgresql"},
        [
            objet("vzEntry", {
                "name": "tcp-5432",
                "etherT": "ip",
                "prot": "tcp",
                "dFromPort": "5432",
                "dToPort": "5432",
            })
        ],
    )

    contrat = objet(
        "vzBrCP",
        {"name": "web-vers-db"},
        [
            objet(
                "vzSubj",
                {"name": "sql"},
                [
                    objet("vzRsSubjFiltAtt", {
                        "tnVzFilterName": "postgresql"
                    })
                ],
            )
        ],
    )

    epg_web = objet(
        "fvAEPg",
        {"name": "web"},
        [
            objet("fvRsBd", {
                "tnFvBDName": "bd-boutique"
            }),
            objet("fvRsCons", {
                "tnVzBrCPName": "web-vers-db"
            }),
        ],
    )

    epg_db = objet(
        "fvAEPg",
        {"name": "db"},
        [
            objet("fvRsBd", {
                "tnFvBDName": "bd-boutique"
            }),
            objet("fvRsProv", {
                "tnVzBrCPName": "web-vers-db"
            }),
        ],
    )

    application = objet(
        "fvAp",
        {"name": "boutique"},
        [epg_web, epg_db],
    )

    return objet(
        "fvTenant",
        {
            "name": TENANT,
            "descr": f"Projet NetOps, etudiant {ETUDIANT}",
        },
        [vrf, bd, filtre, contrat, application],
    )


# ============================================================
# 4. Deploiement du tenant
# ============================================================

def deployer(s):
    """Deploie toute l'architecture avec un seul POST."""

    print("\n=== DEPLOIEMENT DU TENANT ===")

    corps = modele_tenant()

    if PLAN_B:
        enregistrer_etat(True)
        print("POST simule : HTTP 200 simule")

    else:
        r = s.post(
            url("/api/mo/uni.json"),
            json=corps,
            timeout=DELAI,
        )

        controler_reponse(r)
        print(f"POST : HTTP {r.status_code}")

    print(f"Tenant : {TENANT}")
    print("VRF : vrf-prod")
    print("Bridge Domain : bd-boutique")
    print(f"Sous-reseau : {SUBNET}")
    print("Application : boutique")
    print("EPG : web et db")
    print("Contrat : web-vers-db")
    print("Filtre : postgresql (TCP 5432)")
    print("Modele complet envoye en un seul POST.")

    return corps


# ============================================================
# 5. Verification des objets
# ============================================================

def verifier(s):
    """Relit les objets principaux du tenant."""

    print("\n=== VERIFICATION DU TENANT ===")

    if PLAN_B:
        if not tenant_simule_present():
            print(f"{TENANT} : absent")
            return []

        donnees = planb("aci_tenant_contenu.json")

        contenu = json.loads(
            json.dumps(donnees).replace("Atlas-E07", TENANT)
        )

        objets = contenu["imdata"]

    else:
        r = s.get(
            url(f"/api/mo/uni/tn-{TENANT}.json"),
            params={
                "query-target": "subtree",
                "target-subtree-class": "fvCtx,fvBD,fvAEPg,vzBrCP",
            },
            timeout=DELAI,
        )

        objets = controler_reponse(r)["imdata"]

    attendus = {
        ("fvCtx", "vrf-prod"),
        ("fvBD", "bd-boutique"),
        ("fvAEPg", "web"),
        ("fvAEPg", "db"),
        ("vzBrCP", "web-vers-db"),
    }

    trouves = set()

    for element in objets:
        for classe, contenu in element.items():
            nom = contenu["attributes"].get("name", "")
            trouves.add((classe, nom))
            print(f"{classe:<12} : {nom}")

    print(f"\nNombre d'objets : {len(objets)}")

    manquants = attendus - trouves

    if not manquants:
        print("Verification : les cinq objets attendus sont presents.")
    else:
        print("Verification incomplete :")

        for classe, nom in sorted(manquants):
            print(f"- Objet manquant : {classe} / {nom}")

    return objets


# ============================================================
# 6. Suppression du tenant
# ============================================================

def supprimer(s):
    """Supprime uniquement le tenant de l'etudiant."""

    print("\n=== SUPPRESSION DU TENANT ===")

    if numero_etudiant() < 1:
        raise SystemExit("Code etudiant invalide.")

    if PLAN_B:
        if not tenant_simule_present():
            print(f"{TENANT} : deja absent.")
            return

        enregistrer_etat(False)
        print("DELETE simule : HTTP 200 simule")

    else:
        r = s.delete(
            url(f"/api/mo/uni/tn-{TENANT}.json"),
            timeout=DELAI,
        )

        controler_reponse(r)
        print(f"DELETE : HTTP {r.status_code}")

    print(f"Demande de suppression de {TENANT} terminee.")


# ============================================================
# Programme principal
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description="Gestion du datacenter Cisco ACI"
    )

    parser.add_argument(
        "action",
        nargs="?",
        choices=["lister", "deployer", "verifier", "supprimer"],
    )

    args = parser.parse_args()

    if PLAN_B:
        print("Mode : PLAN B - donnees enregistrees et simulation locale")
    else:
        print("Mode : REEL - sandbox Cisco APIC")

    s = connexion()

    try:
        if args.action == "lister":
            lister_tenants(s)

        elif args.action == "deployer":
            deployer(s)

        elif args.action == "verifier":
            verifier(s)

        elif args.action == "supprimer":
            supprimer(s)

        else:
            lister_tenants(s)
            deployer(s)
            verifier(s)

    finally:
        s.close()


if __name__ == "__main__":
    executer(main)
