# Projet NetOps Cisco : Atlas Distribution

**Étudiant :** MAALIM Mohamed Zakaria  
**Code étudiant :** E90  
**Filière :** GSR2  
**Établissement :** ENSA Tanger

## Présentation

Ce projet porte sur l'automatisation et la supervision des infrastructures réseau Cisco à travers les API de Catalyst Center, IOS XE et Cisco ACI.

## État d'avancement

| Niveau | Description | État |
|---|---|---|
| 0 | Découverte des API avec Postman | Réalisé |
| 1 | Inventaire automatisé | Réalisé en mode réel et Plan B |
| 2 | Supervision du campus | Réalisé en mode réel et Plan B |
| 3 | Configuration d'un routeur IOS XE | Tests réalisés en Plan B |
| 4 | Automatisation du datacenter ACI | À réaliser |
| 5 | Orchestration globale | À réaliser |

## Installation

Créer et activer un environnement Python virtuel :

```cmd
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

Copier le fichier `.env.exemple` vers `.env`, puis renseigner les paramètres de connexion et le code étudiant E90.

Le fichier `.env` contient les informations d'authentification et ne doit pas être ajouté au dépôt Git.

## Utilisation

### Niveau 1 : Inventaire

```cmd
python inventaire.py
```

### Niveau 2 : Supervision

```cmd
python sante.py
```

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

## Mode Plan B

Le mode Plan B permet d'utiliser les réponses enregistrées fournies dans le dossier `planb`.

Pour l'activer temporairement sous Windows :

```cmd
set "PLAN_B=1"
```

Pour supprimer cette variable temporaire et revenir à la configuration du fichier `.env` :

```cmd
set "PLAN_B="
```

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

L'authentification VPN et la négociation CSTP/DTLS ont réussi. Toutefois, la création de l'adaptateur virtuel Wintun a échoué.

Messages d'erreur principaux :

```text
Cannot read registry key ...\Connection\Name or is not string
Set up tun device failed
Send BYE packet: Set up tun device failed
Disconnected
```

La réinstallation du pilote Wintun et l'exécution du client VPN en tant qu'administrateur n'ont pas résolu le problème.

### Solution de continuité

Le niveau 3 a été testé en Plan B à partir des réponses enregistrées fournies par le professeur.

Une simulation locale persistante a été ajoutée pour reproduire les opérations PUT et DELETE ainsi que les vérifications associées.

Les résultats simulés sont explicitement identifiés. Ils ne constituent pas des preuves de modification du routeur réel.

Les opérations réelles RESTCONF et la vérification SSH restent à valider. L'acceptation de la simulation des écritures RESTCONF reste à confirmer auprès du professeur.

## Documentation et preuves

Les réponses aux questions, les résultats des tests et les explications techniques sont regroupés dans `REPONSES.md`.

Les captures sont classées par niveau dans le dossier `captures`.

## Précautions

- Ne jamais publier les identifiants et les jetons d'authentification.
- Ne jamais modifier l'interface GigabitEthernet1 du routeur.
- Limiter les opérations de configuration à l'interface Loopback de l'étudiant.
- Distinguer systématiquement les résultats réels des résultats simulés.