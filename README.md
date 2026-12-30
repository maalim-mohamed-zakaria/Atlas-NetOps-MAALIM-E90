# Projet NetOps Cisco : Atlas Distribution

**Étudiant :** MAALIM Mohamed Zakaria  
**Code étudiant :** E90  
**Filière :** GSR2  
**Établissement :** ENSA Tanger

## Présentation

Ce projet porte sur l'automatisation et la supervision des infrastructures réseau Cisco à travers les API de Catalyst Center, IOS XE et Cisco ACI.

Il permet d'automatiser l'inventaire des équipements, la supervision du campus, la configuration d'un routeur et le déploiement d'une architecture réseau dans un datacenter.

## État d'avancement

| Niveau | Description | État |
|---|---|---|
| 0 | Découverte des API avec Postman | Réalisé |
| 1 | Inventaire automatisé | Réalisé en mode réel et Plan B |
| 2 | Supervision du campus | Réalisé en mode réel et Plan B |
| 3 | Configuration d'un routeur IOS XE | Réalisé en mode réel sur On-Demand et Plan B |
| 4 | Automatisation du datacenter ACI | Réalisé en mode réel et Plan B |
| 5 | Orchestration globale |Réalisé en mode réel et Plan B |

## Installation

Créer et activer un environnement Python virtuel :

```cmd
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

Copier le fichier `.env.exemple` vers `.env`, puis renseigner les paramètres de connexion et le code étudiant E90.

Le fichier `.env` contient les informations d'authentification et ne doit pas être ajouté au dépôt Git.

## Paramètres propres à l'étudiant

| Paramètre | Valeur |
|---|---|
| Code étudiant | E90 |
| Interface Loopback | Loopback190 |
| Adresse Loopback | 10.100.90.1/32 |
| Tenant ACI | Atlas-E90 |
| Passerelle du sous-réseau ACI | 10.190.1.1/24 |

## Utilisation

### Niveau 1 : Inventaire

```cmd
python inventaire.py
```

Le script affiche les équipements du campus et génère le fichier `inventaire.csv`.

### Niveau 2 : Supervision

```cmd
python sante.py
```

Le script génère le fichier `rapport_sante.md`, contenant les alertes, l'état des équipements, la santé des clients et les incidents ouverts.

### Niveau 3 : Routeur IOS XE

```cmd
python routeur.py lire
python routeur.py creer
python routeur.py verifier
python routeur.py netconf
python routeur.py supprimer
```

L'exécution sans argument enchaîne automatiquement les quatre premières actions :

```cmd
python routeur.py
```

Les opérations de configuration concernent exclusivement Loopback190.

### Niveau 4 : Datacenter ACI

```cmd
python datacenter.py lister
python datacenter.py deployer
python datacenter.py verifier
python datacenter.py supprimer
```

L'exécution sans argument permet de lister les tenants, de déployer le tenant de l'étudiant et de vérifier son contenu :

```cmd
python datacenter.py
```

L'architecture déployée contient les éléments suivants :

| Objet | Nom ou valeur |
|---|---|
| Tenant | Atlas-E90 |
| VRF | vrf-prod |
| Bridge Domain | bd-boutique |
| Passerelle | 10.190.1.1/24 |
| Application Profile | boutique |
| EPG consommateur | web |
| EPG fournisseur | db |
| Contrat | web-vers-db |
| Filtre | postgresql |
| Protocole | TCP |
| Port de destination | 5432 |
### Niveau 5 : Orchestration globale

Le script `atlas.py` centralise les fonctionnalités des quatre modules précédents dans une interface unique en ligne de commande.

```cmd
python atlas.py -h
python atlas.py inventaire
python atlas.py sante
python atlas.py deployer
python atlas.py etat
python atlas.py nettoyer
```

| Commande | Fonction |
|---|---|
| inventaire | Inventaire et export CSV |
| sante | Supervision et rapport de santé |
| deployer | Déploiement et vérification des ressources |
| etat | Consultation de l'état des ressources |
| nettoyer | Suppression et vérification de l'absence des ressources |

Les commandes de déploiement et de nettoyage sont idempotentes pour les ressources contrôlées.

#### Séquence de démonstration

```cmd
set "PLAN_B=0"
python atlas.py etat
python atlas.py deployer
python atlas.py deployer
python atlas.py etat
python atlas.py nettoyer
python atlas.py etat
```

Cette séquence permet de vérifier l'état initial, le déploiement, son idempotence, la conformité des ressources et leur suppression finale.

Le mode réel nécessite un accès fonctionnel aux sandboxes Cisco et une connexion VPN active pour le routeur Catalyst 8000v On-Demand.

## Mode Plan B

Le mode Plan B permet d'utiliser les réponses enregistrées fournies dans le dossier `planb`.

Pour l'activer temporairement sous Windows :

```cmd
set "PLAN_B=1"
```

Pour imposer temporairement le mode réel :

```cmd
set "PLAN_B=0"
```

Pour supprimer cette variable temporaire et revenir à la configuration du fichier `.env` :

```cmd
set "PLAN_B="
```

Les simulations locales des opérations de configuration sont explicitement distinguées des opérations effectuées sur les équipements réels.

## Journal des difficultés techniques

### 26/12/2026 : Catalyst 8000v Always-On

Les tentatives de connexion à la sandbox `devnetsandboxiosxec8k.cisco.com` ont rencontré les difficultés suivantes :

| Service | Port | Résultat |
|---|---|---|
| SSH | 22 | Connexion TCP établie, authentification refusée ou interrompue |
| WebUI | 443 | Wrong Credentials. Please Login again. |
| RESTCONF | 443 | HTTP 404 Not Found (openresty) |
| NETCONF | 830 | TcpTestSucceeded : False |

Plusieurs réservations, renouvellements des identifiants et changements de réseau ont été effectués sans résoudre ces difficultés.

Les requêtes RESTCONF ont été testées avec Postman et Python.

### 26/12/2026 : Tentative complémentaire On-Demand

Une tentative d'accès à une sandbox On-Demand a été réalisée avec OpenConnect sous Windows.

L'authentification VPN et la négociation CSTP/DTLS ont réussi. Toutefois, la création de l'adaptateur virtuel Wintun a initialement échoué.

Messages d'erreur principaux :

```text
Cannot read registry key ...\Connection\Name or is not string
Set up tun device failed
Send BYE packet: Set up tun device failed
Disconnected
```

La réinstallation du pilote Wintun et l'exécution du client VPN en tant qu'administrateur n'ont pas immédiatement résolu le problème.

### Solution de continuité : Plan B

Afin de poursuivre le projet malgré les difficultés de connexion, le niveau 3 a initialement été testé en Plan B à partir des réponses enregistrées fournies par le professeur.

Une simulation locale persistante a été ajoutée pour reproduire les opérations PUT et DELETE ainsi que les vérifications associées.

Les résultats simulés sont explicitement identifiés. Ils ne constituent pas des preuves de modification du routeur réel.

### 26/12/2026 : Rétablissement de la connexion VPN

Après plusieurs tentatives, une connexion VPN fonctionnelle a finalement été établie avec OpenConnect vers la sandbox Catalyst 8000v On-Demand.

Le routeur est accessible à l'adresse privée `10.10.20.48`.

Les tests de connectivité ont confirmé l'accessibilité des trois ports nécessaires :

| Service | Port | Résultat |
|---|---|---|
| SSH | 22 | TcpTestSucceeded : True |
| RESTCONF | 443 | TcpTestSucceeded : True |
| NETCONF | 830 | TcpTestSucceeded : True |

L'authentification SSH a également réussi.

La cause exacte de l'échec initial de création de l'adaptateur Wintun n'a pas été formellement identifiée.

### Validation du niveau 3 en mode réel

Après le rétablissement de la connexion VPN, toutes les actions du script `routeur.py` ont été testées sur le routeur IOS XE accessible dans la sandbox On-Demand.

| Manipulation | Résultat obtenu |
|---|---|
| Lecture du routeur | Nom et sept interfaces récupérés |
| Première création de Loopback190 | HTTP 201 |
| Deuxième création de Loopback190 | HTTP 204 |
| Vérification RESTCONF | Adresse et description conformes |
| Lecture NETCONF | Configuration XML récupérée |
| Vérification SSH | Configuration confirmée |
| Suppression de Loopback190 | HTTP 204 |
| Vérification après suppression | Loopback190 absente |
| Deuxième suppression | Aucune erreur |
| Exécution automatique | Quatre premières actions exécutées avec succès |

Les paramètres affichés de l'interface GigabitEthernet1 sont restés inchangés.

Les captures du Plan B ont été conservées afin de documenter les tests de continuité réalisés avant le rétablissement de la connexion.

La sandbox On-Demand a été utilisée comme solution alternative à la sandbox Always-On initialement prévue. Cette différence est explicitement documentée et son acceptation reste à confirmer auprès du professeur.

## Validation du niveau 4

Le niveau 4 a été réalisé sur la sandbox Cisco APIC à l'adresse `https://sandboxapicdc.cisco.com`.

Les premières manipulations ont été effectuées avec Postman, puis automatisées avec le script `datacenter.py`.

| Manipulation | Résultat obtenu |
|---|---|
| Authentification APIC | HTTP 200 |
| Liste initiale des tenants dans Postman | 23 tenants |
| Création du tenant avec Postman | HTTP 200 |
| Lecture du contenu | 5 objets attendus |
| Vérification graphique APIC | Architecture présente |
| Vérification du filtre | TCP, port 5432 |
| Vérification du sous-réseau | 10.190.1.1/24 |
| Déploiement Python | HTTP 200 |
| Deuxième déploiement | HTTP 200, objets attendus conservés |
| Suppression Python | HTTP 200 |
| Vérification après suppression | Atlas-E90 absent |
| Exécution automatique | Réussie |
| Exécution en Plan B | Réussie |

Les cinq objets recherchés par la requête de vérification sont la VRF, le Bridge Domain, les deux EPG et le contrat.

Le filtre PostgreSQL et le sous-réseau ont également été vérifiés dans l'interface graphique APIC.

Les tests du Plan B constituent une validation complémentaire du fonctionnement hors connexion.

## Validation du niveau 5

L'orchestrateur `atlas.py` a été testé en mode réel et en Plan B.

| Manipulation | Résultat |
|---|---|
| Compilation et aide | Réussies |
| Inventaire du campus | Quatre équipements joignables |
| Supervision | Score global de 100/100 |
| Premier déploiement | Réussi |
| Idempotence du déploiement | Validée |
| Vérification des ressources | Conforme |
| Premier nettoyage | Réussi |
| Idempotence du nettoyage réel | Validée |
| État final réel | Ressources absentes |
| Déploiement en Plan B | Réussi |
| Idempotence du déploiement en Plan B | Validée |
| État final en Plan B | Ressources absentes |

La détection du tenant existant a été corrigée après inspection de la structure JSON retournée par APIC.

La vérification globale contrôle l'adresse de la Loopback et la présence des cinq objets ACI attendus.

En cas d'échec partiel, le nettoyage doit être déclenché manuellement.

Les fichiers `inventaire.csv` et `rapport_sante.md` sont générés automatiquement lors de l'exécution des scripts. Ils ne sont pas suivis par Git. Les preuves expérimentales sont conservées dans le dossier `captures`.

## Documentation et preuves

Les réponses aux questions, les résultats des tests et les explications techniques sont regroupés dans `REPONSES.md`.

Les captures sont classées par niveau dans le dossier `captures`.

| Dossier | Contenu |
|---|---|
| captures/niveau0 | Découverte des API et authentification |
| captures/niveau1 | Inventaire et gestion des erreurs |
| captures/niveau2 | Supervision et rapports de santé |
| captures/niveau3 | Diagnostics, tests Plan B et tests réels IOS XE |
| captures/niveau4 | Déploiement et vérification du datacenter ACI |
| captures/niveau5 | Orchestration globale, idempotence et nettoyage en mode réel et Plan B |

## Vidéo de démonstration finale

La vidéo présente le fonctionnement de l'outil Atlas NetOps sur les sandboxes réelles :

- Vérification de l'état initial des ressources.
- Déploiement de la Loopback190 et du tenant Atlas-E90.
- Vérification de l'idempotence par un second déploiement.
- Vérification de l'état des ressources après déploiement.
- Nettoyage final des ressources.

[Consulter la vidéo de démonstration finale](https://drive.google.com/file/d/1CvkIOgNILjbAT0-zaVe3A5F29WAj91Kz/view?usp=sharing)

## Précautions

- Ne jamais publier les identifiants et les jetons d'authentification.
- Ne jamais ajouter le fichier `.env` au dépôt Git.
- Ne jamais modifier l'interface GigabitEthernet1 du routeur.
- Limiter les opérations de configuration à l'interface Loopback de l'étudiant.
- Limiter les opérations ACI au tenant Atlas-E90.
- Ne jamais modifier les ressources appartenant aux autres utilisateurs.
- Distinguer systématiquement les résultats réels des résultats simulés.
- Supprimer les ressources de test de l'étudiant après les manipulations.
