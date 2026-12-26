
"""Niveau 3 : Configuration d'un routeur IOS XE par API."""

import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET

import requests
from ncclient import manager
from ncclient.operations.errors import OperationError
from ncclient.transport.errors import SSHError

from commun import (
    DELAI,
    PLAN_B,
    VERIFIER_TLS,
    ETUDIANT,
    executer,
    param,
    planb,
    numero_etudiant,
)


DOSSIER = Path(__file__).resolve().parent
MASQUE = "255.255.255.255"
DESCRIPTION = f"Projet Atlas - etudiant {ETUDIANT}"

FICHIER_SIMULATION = (
    DOSSIER / f".routeur_simulation_{ETUDIANT}.json"
)

NS_INTERFACES = "urn:ietf:params:xml:ns:yang:ietf-interfaces"
NS_IP = "urn:ietf:params:xml:ns:yang:ietf-ip"

CHEMIN_INTERFACES = "ietf-interfaces:interfaces"

ENTETES = {
    "Accept": "application/yang-data+json",
    "Content-Type": "application/yang-data+json",
}


# ==================================================
# Identification de la Loopback de l'etudiant
# ==================================================

def nom_loopback():
    return f"Loopback{100 + numero_etudiant()}"


def adresse_loopback():
    return f"10.100.{numero_etudiant()}.1"


def chemin_loopback():
    return (
        f"{CHEMIN_INTERFACES}/interface={nom_loopback()}"
    )


def configuration_loopback():
    return {
        "name": nom_loopback(),
        "description": DESCRIPTION,
        "type": "iana-if-type:softwareLoopback",
        "enabled": True,
        "ietf-ip:ipv4": {
            "address": [
                {
                    "ip": adresse_loopback(),
                    "netmask": MASQUE,
                }
            ]
        },
    }


# ==================================================
# Communication RESTCONF
# ==================================================

def restconf(methode, chemin, donnees=None):
    hote = param("XE_HOST")
    port = param("XE_RESTCONF_PORT", "443")

    url = f"https://{hote}:{port}/restconf/data/{chemin}"

    return requests.request(
        methode,
        url,
        auth=(param("XE_USER"), param("XE_PASSWORD")),
        headers=ENTETES,
        json=donnees,
        verify=VERIFIER_TLS,
        timeout=DELAI,
    )


# ==================================================
# Plan B : simulation locale persistante
# ==================================================

def charger_simulation():
    if FICHIER_SIMULATION.exists():
        return json.loads(
            FICHIER_SIMULATION.read_text(encoding="utf-8")
        )

    donnees = planb("restconf_interfaces.json")

    interfaces = donnees[
        "ietf-interfaces:interfaces"
    ]["interface"]

    # Retirer uniquement la Loopback d'exemple E07
    # de la copie locale, jamais du fichier fourni.
    return [
        interface
        for interface in interfaces
        if not (
            interface.get("name") == "Loopback107"
            and interface.get("description")
            == "Projet Atlas - etudiant E07"
        )
    ]


def sauvegarder_simulation(interfaces):
    FICHIER_SIMULATION.write_text(
        json.dumps(
            interfaces,
            indent=4,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def obtenir_interfaces():
    if PLAN_B:
        return charger_simulation()

    reponse = restconf("GET", CHEMIN_INTERFACES)
    reponse.raise_for_status()

    return reponse.json()[
        "ietf-interfaces:interfaces"
    ]["interface"]


def trouver_loopback(interfaces):
    return next(
        (
            interface
            for interface in interfaces
            if interface.get("name") == nom_loopback()
        ),
        None,
    )


def afficher_mode():
    if PLAN_B:
        print(
            "Mode : PLAN B - donnees enregistrees "
            "et simulation locale"
        )
    else:
        print("Mode : REEL - sandbox Cisco")


# ==================================================
# Action 1 : Lire le routeur et ses interfaces
# ==================================================

def lire():
    print("\n=== LECTURE DU ROUTEUR ===")

    if PLAN_B:
        donnees = planb("restconf_hostname.json")
    else:
        reponse = restconf(
            "GET",
            "Cisco-IOS-XE-native:native/hostname",
        )
        reponse.raise_for_status()
        donnees = reponse.json()

    hostname = donnees["Cisco-IOS-XE-native:hostname"]

    print(f"Routeur : {hostname}")
    print()

    print(
        f"{'Interface':<20}"
        f"{'Adresse':<32}"
        f"{'Active':<10}"
        f"Description"
    )
    print("-" * 100)

    for interface in obtenir_interfaces():
        adresses = interface.get(
            "ietf-ip:ipv4", {}
        ).get("address", [])

        adresse = ", ".join(
            f"{a['ip']}/{a.get('netmask', '')}"
            for a in adresses
        ) or "-"

        print(
            f"{interface.get('name', '-'):<20}"
            f"{adresse:<32}"
            f"{str(interface.get('enabled', False)):<10}"
            f"{interface.get('description', '-')}"
        )


# ==================================================
# Action 2 : Creer la Loopback
# ==================================================

def creer():
    print("\n=== CREATION DE LA LOOPBACK ===")

    configuration = configuration_loopback()

    interfaces = obtenir_interfaces()
    existante = trouver_loopback(interfaces)

    if existante and existante.get(
        "description"
    ) != DESCRIPTION:
        raise SystemExit(
            "Interface existante non identifiee "
            "comme appartenant a cet etudiant."
        )

    if PLAN_B:
        if existante is None:
            interfaces.append(configuration)
            code = 201
        else:
            interfaces = [
                configuration
                if i.get("name") == nom_loopback()
                else i
                for i in interfaces
            ]
            code = 204

        sauvegarder_simulation(interfaces)

        print(
            f"{nom_loopback()} : PUT simule "
            f"(HTTP {code} simule)"
        )

    else:
        reponse = restconf(
            "PUT",
            chemin_loopback(),
            {
                "ietf-interfaces:interface": [
                    configuration
                ]
            },
        )

        reponse.raise_for_status()

        print(
            f"{nom_loopback()} : creee ou mise a jour "
            f"(HTTP {reponse.status_code})"
        )

    print(f"Adresse : {adresse_loopback()}")
    print(f"Masque : {MASQUE}")
    print(f"Description : {DESCRIPTION}")


# ==================================================
# Action 3 : Verifier la Loopback
# ==================================================

def verifier():
    print("\n=== VERIFICATION DE LA LOOPBACK ===")

    interface = trouver_loopback(
        obtenir_interfaces()
    )

    if interface is None:
        print(f"{nom_loopback()} : absente")
        return False

    adresses = interface.get(
        "ietf-ip:ipv4", {}
    ).get("address", [])

    conforme = any(
        adresse.get("ip") == adresse_loopback()
        and adresse.get("netmask") == MASQUE
        for adresse in adresses
    )

    print(f"Interface : {nom_loopback()}")
    print(f"Description : {interface.get('description')}")

    for adresse in adresses:
        print(
            f"Adresse : {adresse.get('ip')}"
            f"/{adresse.get('netmask')}"
        )

    if conforme:
        print("Verification : adresse conforme")
    else:
        print("Verification : adresse NON conforme")

    return conforme


# ==================================================
# Action 4 : Lecture NETCONF
# ==================================================

def netconf():
    print("\n=== LECTURE NETCONF ===")

    if PLAN_B:
        interface = trouver_loopback(
            obtenir_interfaces()
        )

        if interface is None:
            print(f"{nom_loopback()} : absente")
            return

        racine = ET.fromstring(
            planb("netconf_loopback.xml")
        )

        element = racine.find(
            f".//{{{NS_INTERFACES}}}interface"
        )

        element.find(
            f"{{{NS_INTERFACES}}}name"
        ).text = nom_loopback()

        element.find(
            f"{{{NS_INTERFACES}}}description"
        ).text = interface.get("description", "")

        adresse = element.find(
            f".//{{{NS_IP}}}ip"
        )

        adresses = interface.get(
            "ietf-ip:ipv4", {}
        ).get("address", [])

        if not adresses:
            print("Aucune adresse IPv4 configuree.")
            return

        adresse.text = adresses[0]["ip"]

        element.find(
            f".//{{{NS_IP}}}netmask"
        ).text = adresses[0]["netmask"]

        ET.indent(racine, space="  ")

        # Conserver le prefixe utilise dans la
        # valeur YANG ianaift:softwareLoopback.
        type_interface = element.find(
            f"{{{NS_INTERFACES}}}type"
        )
        type_interface.set(
            "xmlns:ianaift",
            "urn:ietf:params:xml:ns:yang:iana-if-type",
        )

        print("XML adapte du fichier Plan B :")
        print(
            ET.tostring(racine, encoding="unicode")
        )

        return

    filtre = f"""
    <interfaces xmlns="{NS_INTERFACES}">
        <interface>
            <name>{nom_loopback()}</name>
        </interface>
    </interfaces>
    """

    try:
        with manager.connect(
            host=param("XE_HOST"),
            port=int(param("XE_NETCONF_PORT", "830")),
            username=param("XE_USER"),
            password=param("XE_PASSWORD"),
            hostkey_verify=VERIFIER_TLS,
            allow_agent=False,
            look_for_keys=False,
            device_params={"name": "iosxe"},
            timeout=DELAI,
        ) as connexion:

            resultat = connexion.get_config(
                source="running",
                filter=("subtree", filtre),
            )

            print(resultat.xml)

    except (SSHError, OperationError, OSError) as erreur:
        raise SystemExit(
            f"Erreur NETCONF : {erreur}"
        )


# ==================================================
# Action 5 : Supprimer la Loopback
# ==================================================

def supprimer():
    print("\n=== SUPPRESSION DE LA LOOPBACK ===")

    interfaces = obtenir_interfaces()
    interface = trouver_loopback(interfaces)

    if interface is None:
        print(
            f"{nom_loopback()} : deja absente, "
            "aucune modification."
        )
        return

    if interface.get("description") != DESCRIPTION:
        raise SystemExit(
            "Suppression refusee : "
            "interface non identifiee comme la notre."
        )

    if PLAN_B:
        interfaces = [
            i for i in interfaces
            if i.get("name") != nom_loopback()
        ]

        sauvegarder_simulation(interfaces)

        print(
            f"{nom_loopback()} : DELETE simule "
            "(HTTP 204 simule)"
        )

    else:
        reponse = restconf(
            "DELETE",
            chemin_loopback(),
        )

        if reponse.status_code == 404:
            print(f"{nom_loopback()} : deja absente")
            return

        reponse.raise_for_status()

        print(
            f"{nom_loopback()} : supprimee "
            f"(HTTP {reponse.status_code})"
        )


# ==================================================
# Programme principal
# ==================================================

def main():
    analyseur = argparse.ArgumentParser(
        description="Configuration du routeur Atlas"
    )

    analyseur.add_argument(
        "action",
        nargs="?",
        choices=[
            "lire",
            "creer",
            "verifier",
            "netconf",
            "supprimer",
        ],
    )

    arguments = analyseur.parse_args()

    afficher_mode()

    actions = {
        "lire": lire,
        "creer": creer,
        "verifier": verifier,
        "netconf": netconf,
        "supprimer": supprimer,
    }

    if arguments.action:
        actions[arguments.action]()
    else:
        lire()
        creer()

        if verifier():
            netconf()
        else:
            raise SystemExit(
                "Verification echouee."
            )


if __name__ == "__main__":
    executer(main)
