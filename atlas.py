
import argparse

import inventaire
import sante
import routeur
import datacenter

from commun import ETUDIANT, PLAN_B, executer


# ============================================================
# PARAMETRES DU PROJET
# ============================================================

TENANT = f"Atlas-{ETUDIANT}"

OBJETS_ATTENDUS = {
    ("fvCtx", "vrf-prod"),
    ("fvBD", "bd-boutique"),
    ("fvAEPg", "web"),
    ("fvAEPg", "db"),
    ("vzBrCP", "web-vers-db"),
}


# ============================================================
# FONCTIONS DE VERIFICATION
# ============================================================

def afficher_mode():
    """Affiche le mode d'execution."""

    if PLAN_B:
        print("Mode : PLAN B - simulation locale")
    else:
        print("Mode : REEL - sandboxes Cisco")


def loopback_presente():
    """Verifie la presence de la Loopback de l'etudiant."""

    interfaces = routeur.obtenir_interfaces()

    interface = routeur.trouver_loopback(interfaces)

    return interface is not None



    """Verifie la presence du tenant de l'etudiant."""

    tenants = datacenter.lister_tenants(session)
def tenant_present(session):
    """Verifie la presence du tenant de l'etudiant."""

    tenants = datacenter.lister_tenants(session)

    return any(
        element["fvTenant"]["attributes"]["name"] == TENANT
        for element in tenants
    )


def verifier_objets_aci(objets):
    """Controle les cinq objets ACI attendus."""

    trouves = set()

    for objet in objets:

        for classe, contenu in objet.items():

            attributs = contenu.get("attributes", {})

            nom = attributs.get("name")

            trouves.add((classe, nom))

    manquants = OBJETS_ATTENDUS - trouves

    if manquants:

        print("Objets ACI manquants :")

        for classe, nom in sorted(manquants):
            print(f"- {classe} : {nom}")

        return False

    return True


# ============================================================
# COMMANDE INVENTAIRE
# ============================================================

def commande_inventaire():
    """Execute l'inventaire du niveau 1."""

    inventaire.main()


# ============================================================
# COMMANDE SANTE
# ============================================================

def commande_sante():
    """Execute la supervision du niveau 2."""

    sante.main()


# ============================================================
# COMMANDE DEPLOYER
# ============================================================

def commande_deployer():
    """Deploie et verifie les ressources de l'etudiant."""

    afficher_mode()

    print()
    print(f"Deploiement de l'application de l'etudiant {ETUDIANT}")
    print()

    nom = routeur.nom_loopback()

    session = datacenter.connexion()

    try:

        # 1. Configuration du routeur

        print("=== 1/3 ROUTEUR ===")

        existait = loopback_presente()

        routeur.creer()

        if not routeur.verifier():
            raise SystemExit(
                f"Echec : configuration de {nom} non conforme."
            )

        if existait:
            print(f"1/3 Routeur : {nom} deja la, configuration conforme")
        else:
            print(f"1/3 Routeur : {nom} creee")

        # 2. Configuration du datacenter

        print()
        print("=== 2/3 DATACENTER ===")

        existait = tenant_present(session)

        datacenter.deployer(session)

        if existait:
            print(f"2/3 Datacenter : {TENANT} deja la")
        else:
            print(f"2/3 Datacenter : {TENANT} cree")

        # 3. Verification globale

        print()
        print("=== 3/3 VERIFICATION ===")

        routeur_ok = routeur.verifier()

        objets = datacenter.verifier(session)

        aci_ok = verifier_objets_aci(objets)

        if routeur_ok and aci_ok:

            print()
            print(
                "3/3 Verification : conforme "
                f"({len(OBJETS_ATTENDUS)} objets ACI attendus relus)"
            )

            print("Deploiement termine avec succes.")

        else:

            raise SystemExit(
                "Echec : verification globale non conforme."
            )

    finally:

        session.close()


# ============================================================
# COMMANDE ETAT
# ============================================================

def commande_etat():
    """Affiche l'etat des ressources de l'etudiant."""

    afficher_mode()

    print()
    print(f"=== ETAT DE L'APPLICATION {ETUDIANT} ===")

    nom = routeur.nom_loopback()
    adresse = routeur.adresse_loopback()

    # Etat du routeur

    if loopback_presente():

        if routeur.verifier():
            etat_routeur = "PRESENTE ET CONFORME"
        else:
            etat_routeur = "PRESENTE MAIS NON CONFORME"

    else:

        etat_routeur = "ABSENTE"

    # Etat du datacenter

    session = datacenter.connexion()

    try:

        if tenant_present(session):

            objets = datacenter.verifier(session)

            if verifier_objets_aci(objets):
                etat_aci = "PRESENT ET CONFORME"
            else:
                etat_aci = "PRESENT MAIS NON CONFORME"

        else:

            etat_aci = "ABSENT"

    finally:

        session.close()

    # Synthese

    print()
    print("=== SYNTHESE ===")
    print(f"Etudiant   : {ETUDIANT}")
    print(f"Loopback   : {nom}")
    print(f"Adresse    : {adresse}/32")
    print(f"Etat       : {etat_routeur}")
    print(f"Tenant ACI : {TENANT}")
    print(f"Etat       : {etat_aci}")


# ============================================================
# COMMANDE NETTOYER
# ============================================================

def commande_nettoyer():
    """Supprime uniquement les ressources de l'etudiant."""

    afficher_mode()

    print()
    print(f"Nettoyage de l'application de l'etudiant {ETUDIANT}")

    nom = routeur.nom_loopback()

    session = datacenter.connexion()

    try:

        # 1. Suppression de la Loopback

        print()
        print("=== 1/3 NETTOYAGE DU ROUTEUR ===")

        if loopback_presente():

            routeur.supprimer()

            print(f"1/3 Routeur : {nom} supprimee")

        else:

            print(f"1/3 Routeur : {nom} deja absente")

        # 2. Suppression du tenant

        print()
        print("=== 2/3 NETTOYAGE DU DATACENTER ===")

        if tenant_present(session):

            datacenter.supprimer(session)

            print(f"2/3 Datacenter : {TENANT} demande de suppression envoyee")

        else:

            print(f"2/3 Datacenter : {TENANT} deja absent")

        # 3. Verification du nettoyage

        print()
        print("=== 3/3 VERIFICATION DU NETTOYAGE ===")

        routeur_absent = not loopback_presente()

        aci_absent = not tenant_present(session)

        if routeur_absent and aci_absent:

            print(f"{nom} : absente")
            print(f"{TENANT} : absent")
            print("3/3 Verification : nettoyage conforme")
            print("Nettoyage termine avec succes.")

        else:

            raise SystemExit(
                "Echec : certaines ressources sont encore presentes."
            )

    finally:

        session.close()


# ============================================================
# INTERFACE EN LIGNE DE COMMANDE
# ============================================================

def main():
    """Point d'entree de l'orchestrateur Atlas."""

    parser = argparse.ArgumentParser(
        prog="atlas.py",
        description=(
            "Atlas Distribution : outil NetOps Cisco "
            "d'inventaire, de supervision et d'orchestration."
        ),
        epilog=(
            "Les operations de configuration sont limitees "
            "aux ressources de l'etudiant."
        ),
    )

    commandes = parser.add_subparsers(
        dest="commande",
        required=True,
        title="Commandes disponibles",
    )

    commandes.add_parser(
        "inventaire",
        help="Afficher et exporter l'inventaire du campus.",
    )

    commandes.add_parser(
        "sante",
        help="Generer le rapport de sante du campus.",
    )

    commandes.add_parser(
        "deployer",
        help="Creer et verifier la Loopback et le tenant ACI.",
    )

    commandes.add_parser(
        "etat",
        help="Afficher l'etat de la Loopback et du tenant ACI.",
    )

    commandes.add_parser(
        "nettoyer",
        help="Supprimer et verifier les ressources de l'etudiant.",
    )

    args = parser.parse_args()

    actions = {
        "inventaire": commande_inventaire,
        "sante": commande_sante,
        "deployer": commande_deployer,
        "etat": commande_etat,
        "nettoyer": commande_nettoyer,
    }

    actions[args.commande]()


if __name__ == "__main__":
    executer(main)
