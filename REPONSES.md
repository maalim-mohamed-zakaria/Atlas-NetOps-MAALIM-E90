# Projet NetOps Cisco : Atlas Distribution



**Réalisé par :** MAALIM Mohamed Zakaria  
**Code étudiant :** E90  
**Filière :** GSR2, ENSA Tanger


---
## Niveau 0 : Découverte avec Postman

### 0.1. Réponses aux questions

#### Question 1 : Quelle méthode HTTP sert à obtenir le jeton ? Pourquoi pas GET ?

La méthode HTTP POST est utilisée pour obtenir le jeton d'authentification auprès de Catalyst Center.

Cette méthode permet de soumettre une demande d'authentification au serveur afin qu'il génère un jeton. La méthode GET est principalement destinée à la consultation de ressources existantes, et non à la génération d'un nouveau jeton.

L'authentification initiale repose sur le mécanisme Basic Auth.

#### Question 2 : Dans quel en-tête le jeton est-il ensuite envoyé ? Que se passe-t-il quand il expire ?

Le jeton est transmis dans l'en-tête HTTP `X-Auth-Token`.

Dans Postman, sa valeur est récupérée à partir de la variable `dnac_token`.

Lorsque le jeton expire, le serveur refuse les requêtes authentifiées et renvoie le code HTTP 401 Unauthorized.

Cette situation a été rencontrée durant nos manipulations. Pour la résoudre, nous avons exécuté une nouvelle fois la requête d'authentification afin de renouveler le jeton.

#### Question 3 : Combien d'équipements compte le campus ? Lesquels sont injoignables ?

L'interrogation de l'API d'inventaire de Catalyst Center a permis d'identifier quatre équipements réseau.

Les quatre équipements présentent un état de joignabilité `Reachable`.

Aucun équipement n'est donc injoignable au moment de notre interrogation.

#### Question 4 : Quel code renvoie la requête sans jeton, et que signifie-t-il ?

La requête envoyée volontairement sans jeton d'authentification renvoie le code HTTP 401 Unauthorized.

Ce code indique que le client ne dispose pas d'une authentification valide pour accéder à la ressource demandée.

La réponse JSON obtenue est :

```json
{
    "message": "Unauthorized"
}
```

Ce résultat confirme le fonctionnement du mécanisme de contrôle d'accès de Catalyst Center.

#### Question 5 : Que signifient les codes 200, 201, 204, 401 et 404 ?

| Code HTTP | Signification | Description |
|---|---|---|
| 200 | OK | La requête a été traitée avec succès. |
| 201 | Created | Une nouvelle ressource a été créée. |
| 204 | No Content | La requête a réussi sans contenu dans le corps de la réponse. |
| 401 | Unauthorized | L'authentification est absente, invalide ou expirée. |
| 404 | Not Found | La ressource demandée est introuvable. |

#### Question 6 : Dans le JSON de la requête 2, quelle clé contient la liste des équipements ? Citez trois champs d'un équipement.

La clé `response` contient la liste des équipements réseau retournés par Catalyst Center.

Trois champs observés dans la réponse sont :

- `hostname` : nom de l'équipement.
- `softwareVersion` : version du système d'exploitation.
- `reachabilityStatus` : état de joignabilité de l'équipement.

Par exemple, l'équipement `sw1` est un commutateur Cisco Catalyst 9000 virtuel, dont l'état de joignabilité est Reachable.

### 0.2. Description détaillée d'une requête réussie

#### Requête : Lister les équipements

**Méthode HTTP :** GET

Cette méthode permet de consulter l'inventaire réseau sans modifier les équipements.

**URL :**

```text
https://sandboxdnac.cisco.com/dna/intent/api/v1/network-device
```

**En-têtes HTTP :**

| En-tête | Valeur | Rôle |
|---|---|---|
| X-Auth-Token | {{dnac_token}} | Authentification auprès du contrôleur. |
| Accept | application/json | Demande une réponse au format JSON. |

**Corps de la requête :** aucun corps nécessaire pour cette consultation.

**Code de retour :** 200 OK.

**Corps de la réponse :** objet JSON contenant notamment la clé `response`, qui regroupe les quatre équipements réseau du campus.

**Résultats expérimentaux :**

| Indicateur | Résultat |
|---|---|
| Code HTTP | 200 OK |
| Temps de réponse | 425 ms |
| Taille de la réponse | 7,73 KB |
| Tests Postman réussis | 1/1 |
| Nombre d'équipements | 4 |
| Équipements joignables | 4 |
| Équipements injoignables | 0 |

### 0.3. Preuves expérimentales

| Figure | Description | Fichier |
|---|---|---|
| 0.1 | Obtention du jeton d'authentification | captures/niveau0/N0_01_Obtention_jeton.png |
| 0.2 | Validation du test d'authentification | captures/niveau0/N0_02_Test_Authentification.PNG |
| 0.3 | Récupération de la liste des équipements | captures/niveau0/N0_03_Liste_Equipements.PNG |
| 0.4 | Erreur volontaire HTTP 401 sans jeton | captures/niveau0/N0_04_Erreur_401.PNG |
| 0.5 | Filtrage de l'équipement sw1 par hostname | captures/niveau0/N0_05_Filtrage_Hostname.PNG |

### 0.4. Conclusion

Les manipulations réalisées avec Postman ont permis de comprendre le fonctionnement des API REST de Cisco Catalyst Center, notamment l'authentification par jeton, la consultation de l'inventaire réseau, le filtrage des équipements et l'interprétation des codes HTTP.

Les requêtes ont été exécutées sur la sandbox réelle de Cisco DevNet, sans recours au Plan B.

Ces résultats constituent la base du développement du script Python d'inventaire prévu au niveau 1.


### 0.5. Préparation complémentaire des sandboxes

La réservation de Catalyst 8000v Always-On a été effectuée. Cependant, malgré plusieurs tests de connexion, une nouvelle réservation et un changement de réseau, les accès SSH, RESTCONF et NETCONF n'ont pas abouti.

Le diagnostic de cette sandbox est reporté au niveau 3.

En revanche, la connexion à ACI Simulator ainsi que l'authentification à son API REST ont été réalisées avec succès. La requête POST vers `/api/aaaLogin.json` a retourné le code HTTP 200 et un jeton d'authentification.

#### Captures complémentaires

| Capture | Description |
|---|---|
| `captures/niveau0/N0_06_Lancement_Catalyst8000v.png` | Lancement de la réservation Catalyst 8000v |
| `captures/niveau0/N0_07_Connexion_APIC.PNG` | Connexion à l'interface APIC |
| `captures/niveau0/N0_08_Authentification_API_APIC.PNG` | Authentification réussie à l'API APIC |

---

## Niveau 1 : Premier script Python, l'inventaire

### 1.1. Objectif

L'objectif de ce niveau est d'automatiser la récupération des équipements réseau du campus Atlas Distribution à l'aide de Python et de l'API REST de Cisco Catalyst Center.

Nous avons développé le script `inventaire.py`, permettant de récupérer les équipements, d'afficher leurs caractéristiques et d'exporter les résultats dans un fichier CSV exploitable avec Microsoft Excel.

### 1.2. Réponses aux questions

#### Question 1 : À quoi sert le paramètre timeout ? Que se passe-t-il sans lui si la sandbox ne répond plus ?

Le paramètre `timeout` permet de limiter le temps d'attente lors d'une communication avec un serveur.

Dans notre projet, la constante `DELAI` définie dans `commun.py` fixe ce délai à 15 secondes.

Sans ce paramètre, le programme pourrait rester bloqué pendant une durée indéterminée si la sandbox ne répond plus.

En cas de dépassement du délai, une exception `requests.exceptions.Timeout` est levée. La fonction `executer()` permet de traiter cette exception et d'afficher un message explicite.

#### Question 2 : Que fait raise_for_status() ?

La méthode `raise_for_status()` vérifie le code HTTP retourné par le serveur.

Lorsque la réponse contient un code d'erreur HTTP de la famille 4xx ou 5xx, elle déclenche une exception `HTTPError`.

Par exemple, lorsque nous avons utilisé volontairement un mot de passe incorrect, Catalyst Center a retourné le code HTTP 401. Cette erreur a été interceptée par la fonction `executer()`, qui a affiché le message suivant :

`401 : identifiants refusés, vérifiez le fichier .env`

Cette méthode permet donc de détecter les erreurs HTTP avant de poursuivre le traitement de la réponse.

#### Question 3 : Pourquoi ranger les mots de passe dans .env plutôt que dans le code ?

Le stockage des identifiants dans le fichier `.env` permet de séparer les paramètres de configuration du code source.

Cette méthode présente plusieurs avantages :

- Éviter d'inscrire directement les mots de passe dans les scripts Python.
- Modifier les identifiants sans modifier le programme.
- Faciliter la réutilisation du code dans différents environnements.
- Éviter la publication accidentelle des identifiants dans Git grâce au fichier `.gitignore`.

Le fichier `.env` doit rester local et ne doit pas être publié dans le dépôt Git.

#### Question 4 : verify=False désactive la vérification du certificat : quel risque en production ?

Le paramètre `verify=False` désactive la vérification du certificat TLS présenté par le serveur HTTPS.

Même si les communications restent chiffrées, le client ne vérifie plus correctement l'identité du serveur distant.

En production, cela expose les communications à des attaques de type Man-in-the-Middle (MITM), permettant notamment l'interception des identifiants, des jetons d'authentification et des données échangées.

Dans notre projet, cette option est utilisée uniquement pour les sandboxes de test Cisco. En production, la vérification TLS doit être activée avec des certificats de confiance.

### 1.3. Résultats obtenus en mode réel

L'exécution du script `inventaire.py` a permis de récupérer quatre équipements depuis Cisco Catalyst Center.

| Nom | Adresse IP | Modèle | Version | État |
|---|---|---|---|---|
| sw1 | 10.10.20.175 | C9KV-UADP-8P | 17.12.1prd9 | Reachable |
| sw2 | 10.10.20.176 | C9KV-UADP-8P | 17.12.1prd9 | Reachable |
| sw3 | 10.10.20.177 | C9KV-UADP-8P | 17.12.1prd9 | Reachable |
| sw4 | 10.10.20.178 | C9KV-UADP-8P | 17.12.1prd9 | Reachable |

Les quatre équipements sont joignables. Le fichier `inventaire.csv` a été généré avec le séparateur point-virgule et ouvert correctement dans Microsoft Excel.

### 1.4. Résultats obtenus en mode Plan B

Le mode Plan B permet d'exécuter le programme à partir des réponses JSON enregistrées dans le dossier `planb`, sans envoyer de requêtes à la sandbox.

| Indicateur | Mode réel | Plan B |
|---|---|---|
| Nombre d'équipements | 4 | 5 |
| Équipements joignables | 4 | 4 |
| Équipements injoignables | 0 | 1 |
| Export CSV | Réussi | Réussi |

En mode Plan B, l'équipement `atlas-acc-02`, d'adresse IP `10.10.20.82`, est identifié comme injoignable.

### 1.5. Gestion des erreurs

Nous avons réalisé plusieurs tests afin de vérifier la robustesse du programme.

| Test | Résultat |
|---|---|
| Mot de passe incorrect | Message HTTP 401 sans Traceback |
| Sandbox inaccessible | Message explicite proposant le Plan B |
| Dépassement du délai | Message indiquant l'absence de réponse en 15 secondes |
| Fichier CSV verrouillé | Message demandant de fermer le fichier dans Excel |

Le mauvais mot de passe et l'adresse inaccessible ont été configurés temporairement à l'aide des variables d'environnement dans CMD.

Le dépassement du délai a été simulé avec la bibliothèque `unittest.mock`, afin de vérifier le traitement de l'exception `Timeout`.

Une gestion supplémentaire de l'exception `PermissionError` a également été ajoutée pour traiter le verrouillage du fichier CSV par Excel.

Après les tests, nous avons restauré le mode réel et régénéré le fichier `inventaire.csv` avec les données de Catalyst Center.

### 1.6. Captures et preuves

| Capture | Description |
|---|---|
| `captures/niveau1/N1_01_Inventaire_Mode_Reel.PNG` | Exécution réussie du script sur la sandbox réelle |
| `captures/niveau1/N1_02_Export_CSV_Excel.PNG` | Vérification du CSV et ouverture dans Excel |
| `captures/niveau1/N1_03_Gestion_Erreur_401.PNG` | Gestion des identifiants incorrects |
| `captures/niveau1/N1_04_Inventaire_Plan_B.PNG` | Exécution et export CSV en mode Plan B |
| `captures/niveau1/N1_05_Gestion_Erreur_CSV.PNG` | Gestion du verrouillage du fichier CSV |
| `captures/niveau1/N1_06_Gestion_Erreur_Connexion.PNG` | Gestion d'une sandbox inaccessible |
| `captures/niveau1/N1_07_Gestion_Timeout.PNG` | Simulation du dépassement du délai d'attente |

### 1.7. Conclusion

Ce niveau nous a permis d'automatiser les opérations précédemment réalisées avec Postman. Le script développé assure l'authentification, la récupération des équipements, l'affichage de l'inventaire et son export au format CSV.

Les tests réalisés ont confirmé son fonctionnement en mode réel et en mode Plan B, ainsi que sa capacité à gérer les erreurs de manière explicite.

Les fonctions `jeton()`, `lire()` et `equipements()` pourront être réutilisées dans les niveaux suivants du projet.

---

## Niveau 2 : Superviser le campus

### 2.1. Objectif

L'objectif de ce niveau est d'automatiser la supervision du campus Atlas Distribution à partir des données fournies par Cisco Catalyst Center.

Nous avons développé le script `sante.py`, qui réutilise les fonctions `jeton()`, `lire()` et `equipements()` du niveau 1 afin de récupérer les indicateurs de santé du réseau, les informations relatives aux clients et les incidents.

Le programme analyse les données collectées, détecte les situations nécessitant une intervention et génère automatiquement un rapport de supervision au format Markdown nommé `rapport_sante.md`.

### 2.2. Réponses aux questions

#### Question 1 : Les trois ressources renvoient-elles la même structure JSON ? Laquelle est la plus difficile à lire, et pourquoi ?

Les trois ressources renvoient des réponses au format JSON contenant une clé `response`. Cependant, les structures internes des données sont différentes.

| Ressource | Structure et champs exploités |
|---|---|
| Santé du réseau | Liste de mesures contenant notamment `healthScore`, `totalCount`, `goodCount`, `fairCount` et `badCount`. |
| Santé des clients | Liste de sites contenant une liste imbriquée `scoreDetail`, dans laquelle se trouvent les catégories de clients, leurs nombres et leurs scores. |
| Incidents | Liste d'incidents contenant notamment les champs `name`, `status` et `priority`. |

La réponse relative à la santé des clients est la plus complexe à exploiter, car elle contient plusieurs niveaux d'imbrication.

Pour récupérer les informations souhaitées, nous devons parcourir la liste `response`, sélectionner le site `global`, puis parcourir la liste `scoreDetail`.

Le type de client est identifié à partir du champ `scoreCategory.value`, qui peut prendre les valeurs `ALL`, `WIRED` ou `WIRELESS`.

Les champs `clientCount` et `scoreValue` permettent ensuite de récupérer respectivement le nombre de clients et leur score de santé.

Un score de -1 signifie qu'aucun client n'est présent. Notre programme traite ce cas particulier en affichant « Aucun client ».

Nous avons également constaté une différence entre les réponses réelles et les fichiers du Plan B concernant les équipements sans score de santé. La réponse réelle utilise le champ `noHealthCount`, tandis que le fichier du Plan B utilise `unmonCount`. Notre programme prend en charge les deux structures.

#### Question 2 : Votre rapport compte combien de requêtes ? Comment le rendre plus rapide s'il fallait le lancer toutes les 5 minutes ?

En mode réel, la génération d'un rapport nécessite cinq requêtes HTTP.

| N° | Méthode | Ressource | Objectif |
|---|---|---|---|
| 1 | POST | `/dna/system/api/v1/auth/token` | Obtention du jeton d'authentification |
| 2 | GET | `/dna/intent/api/v1/network-device` | Récupération des équipements |
| 3 | GET | `/dna/intent/api/v1/network-health` | Récupération de la santé du réseau |
| 4 | GET | `/dna/intent/api/v1/client-health` | Récupération de la santé des clients |
| 5 | GET | `/dna/intent/api/v1/issues` | Récupération des incidents |

Le programme effectue donc une requête POST et quatre requêtes GET.

Pour améliorer les performances dans le cadre d'une exécution toutes les cinq minutes, plusieurs optimisations sont envisageables :

- Réutiliser le jeton d'authentification tant qu'il reste valide, afin d'éviter une nouvelle authentification à chaque exécution.
- Utiliser une session HTTP persistante avec `requests.Session()` pour réutiliser les connexions.
- Exécuter les quatre requêtes GET en parallèle après l'obtention du jeton, puisqu'elles sont indépendantes.
- Mettre en cache l'inventaire des équipements lorsque celui-ci ne change pas fréquemment.
- Planifier l'exécution automatique du programme toutes les cinq minutes.

Ces optimisations permettraient de réduire le temps de génération du rapport ainsi que la charge imposée au contrôleur.

En mode Plan B, aucune requête HTTP n'est nécessaire, puisque les données sont récupérées à partir des fichiers JSON locaux.

#### Question 3 : Comparez avec la supervision SNMP : qu'apporte un contrôleur comme Catalyst Center ?

La supervision SNMP traditionnelle repose principalement sur l'interrogation des équipements réseau afin de récupérer des informations telles que l'état des interfaces, l'utilisation du processeur, la mémoire et les compteurs de trafic.

Catalyst Center propose une approche centralisée de la supervision, en regroupant les informations provenant des différents équipements et en les exposant à travers des API REST.

| Critère | Supervision SNMP | Cisco Catalyst Center |
|---|---|---|
| Accès aux données | Interrogation des agents SNMP | Interrogation centralisée du contrôleur |
| Identification des données | OID et MIB | Ressources API et champs JSON |
| Santé du réseau | Calcul à partir des métriques collectées | Indicateurs de santé consolidés |
| Supervision des clients | Dépend des équipements et des MIB disponibles | Indicateurs dédiés aux clients filaires et sans fil |
| Gestion des incidents | Détection et corrélation par l'outil de supervision | Incidents centralisés et classés par priorité |
| Automatisation | Possible avec des bibliothèques SNMP | Intégration avec des API REST et des scripts Python |

Catalyst Center facilite ainsi la supervision globale du campus, la corrélation des événements et l'automatisation de la production des rapports.

Il ne remplace pas nécessairement SNMP, mais fournit une couche supplémentaire de centralisation, d'analyse et d'automatisation.

### 2.3. Exploration des API avec Postman

Avant le développement du script Python, nous avons interrogé les trois ressources demandées à l'aide de Postman.

| Requête | Code HTTP | Temps de réponse | Tests réussis |
|---|---|---|---|
| Santé du réseau | 200 OK | 206 ms | 1/1 |
| Santé des clients | 200 OK | 990 ms | 1/1 |
| Incidents | 200 OK | 586 ms | 1/1 |

Ces manipulations nous ont permis d'identifier les structures JSON et les champs nécessaires à la génération du rapport.

### 2.4. Développement du script de supervision

Le script `sante.py` repose sur la réutilisation des fonctions développées au niveau 1 et sur plusieurs fonctions dédiées à la supervision.

| Fonction | Rôle |
|---|---|
| `jeton()` | Obtention du jeton d'authentification |
| `lire()` | Interrogation des ressources API ou lecture des fichiers du Plan B |
| `equipements()` | Récupération de l'inventaire réseau |
| `sante_reseau()` | Récupération des indicateurs de santé du réseau |
| `sante_clients()` | Récupération des indicateurs de santé des clients |
| `incidents()` | Récupération des incidents |
| `analyser_clients()` | Extraction des informations relatives aux catégories de clients |
| `incidents_ouverts()` | Filtrage des incidents actifs et tri par priorité |
| `generer_alertes()` | Détection des situations nécessitant une intervention |
| `generer_rapport()` | Construction du rapport Markdown |
| `main()` | Exécution générale du programme |

Le seuil de santé est défini par la constante suivante :

```python
SEUIL_SANTE = 80
```

Le programme déclenche une alerte dans les trois situations suivantes :

- Le score de santé du réseau est strictement inférieur au seuil configuré.
- Au moins un équipement est injoignable.
- Au moins un incident actif possède une priorité P1 ou P2.

Le rapport généré contient quatre parties : alertes, équipements, clients et incidents ouverts.

### 2.5. Résultats obtenus en mode réel

L'exécution du script sur la sandbox réelle de Cisco Catalyst Center a permis d'obtenir les résultats suivants :

| Indicateur | Résultat |
|---|---|
| Score global du réseau | 100/100 |
| Nombre total d'équipements | 4 |
| Équipements en bonne santé | 4 |
| Équipements en santé moyenne | 0 |
| Équipements en mauvaise santé | 0 |
| Équipements injoignables | 0 |
| Nombre total de clients | 0 |
| Clients filaires | 0 |
| Clients sans fil | 0 |
| Incidents ouverts | 0 |
| Alertes déclenchées | 0 |

Les quatre équipements `sw1`, `sw2`, `sw3` et `sw4` sont joignables.

Aucune alerte n'a été déclenchée, car le score du réseau est supérieur au seuil de 80, aucun équipement n'est injoignable et aucun incident ouvert n'a été détecté.

Le rapport `rapport_sante.md` a été généré avec succès et son affichage a été vérifié dans l'aperçu Markdown de Visual Studio Code.

### 2.6. Résultats obtenus en mode Plan B

Afin de vérifier le fonctionnement des mécanismes d'alerte, nous avons exécuté le programme avec les données enregistrées dans le dossier `planb`.

| Indicateur | Mode réel | Plan B |
|---|---|---|
| Score global du réseau | 100 | 75 |
| Nombre d'équipements | 4 | 5 |
| Équipements en bonne santé | 4 | 3 |
| Équipements en santé moyenne | 0 | 1 |
| Équipements en mauvaise santé | 0 | 1 |
| Équipements injoignables | 0 | 1 |
| Nombre total de clients | 0 | 57 |
| Clients filaires | 0 | 18 |
| Clients sans fil | 0 | 39 |
| Incidents ouverts | 0 | 3 |
| Incidents actifs P1 ou P2 | 0 | 2 |
| Alertes déclenchées | 0 | 3 |

Les trois conditions d'alerte ont été déclenchées avec succès :

- Santé du réseau à 75, sous le seuil de 80.
- Équipements injoignables : atlas-acc-02.
- 2 incident(s) actif(s) de priorité P1 ou P2.

Les résultats relatifs à la santé des clients sont les suivants :

| Type de clients | Nombre | Score de santé |
|---|---|---|
| Tous les clients | 57 | 86/100 |
| Clients filaires | 18 | 100/100 |
| Clients sans fil | 39 | 79/100 |

Les incidents ouverts ont été correctement filtrés et triés par priorité.

| Priorité | Incident | État |
|---|---|---|
| P1 | Network Device 10.10.20.82 Is Unreachable From Controller | active |
| P2 | Interface GigabitEthernet1/0/24 is down on atlas-acc-01 | active |
| P3 | High CPU utilization on atlas-wlc-01 | active |

L'incident résolu présent dans le fichier JSON a été exclu du rapport.

### 2.7. Test avec un seuil de santé de 100

Conformément à l'énoncé, nous avons temporairement modifié la constante du seuil de santé :

```python
SEUIL_SANTE = 100
```

Le test a été réalisé en mode Plan B, car le score de santé observé sur la sandbox réelle était égal à 100. Avec une condition strictement inférieure au seuil, ce score réel ne permettait pas de déclencher l'alerte attendue.

| Paramètre | Valeur |
|---|---|
| Mode d'exécution | Plan B |
| Score du réseau | 75 |
| Seuil configuré | 100 |
| Alerte de santé | Déclenchée |

Le message obtenu est :

```text
Santé du réseau à 75, sous le seuil de 100
```

Les deux autres alertes restent présentes, ce qui confirme que la modification du seuil n'affecte pas les autres mécanismes de détection.

Le second rapport a été sauvegardé dans le fichier `captures/niveau2/rapport_sante_seuil100.md`.

### 2.8. Captures et preuves expérimentales

| Figure | Description | Fichier |
|---|---|---|
| 2.1 | Interrogation de la santé du réseau avec Postman | `captures/niveau2/N2_01_Postman_Sante_Reseau.PNG` |
| 2.2 | Interrogation de la santé des clients avec Postman | `captures/niveau2/N2_02_Postman_Sante_Clients.PNG` |
| 2.3 | Interrogation des incidents avec Postman | `captures/niveau2/N2_03_Postman_Incidents.PNG` |
| 2.4 | Exécution du script en mode réel | `captures/niveau2/N2_04_Supervision_Mode_Reel.PNG` |
| 2.5 | Affichage du rapport réel dans VS Code | `captures/niveau2/N2_05_Rapport_Sante_Mode_Reel.PNG` |
| 2.6 | Exécution du script en mode Plan B | `captures/niveau2/N2_06_Supervision_Plan_B.PNG` |
| 2.7 | Affichage du rapport en mode Plan B | `captures/niveau2/N2_07_Rapport_Sante_Plan_B.PNG` |
| 2.8 | Validation de l'alerte avec le seuil de 100 | `captures/niveau2/N2_08_Test_Seuil_100.PNG` |

Les rapports expérimentaux ont également été conservés.

| Fichier | Description |
|---|---|
| `captures/niveau2/rapport_sante_reel.md` | Rapport obtenu sur la sandbox réelle avec un seuil de 80 |
| `captures/niveau2/rapport_sante_planb.md` | Rapport obtenu en mode Plan B avec un seuil de 80 |
| `captures/niveau2/rapport_sante_seuil100.md` | Second rapport obligatoire obtenu avec un seuil de 100 |

### 2.9. Conclusion

Ce niveau nous a permis de transformer les données fournies par Cisco Catalyst Center en un rapport de supervision exploitable par une équipe réseau.

Le script développé automatise la collecte des informations, l'analyse de la santé du campus, la détection des équipements injoignables et le classement des incidents ouverts par priorité.

Les tests réalisés en mode réel et en mode Plan B ont permis de vérifier le fonctionnement du programme dans différentes situations. Le test complémentaire avec un seuil de 100 a également confirmé le fonctionnement du mécanisme d'alerte relatif au score de santé.

Cette réalisation constitue une étape supplémentaire vers l'automatisation globale des opérations réseau du campus Atlas Distribution.
---
# Niveau 3 : Configurer un routeur IOS XE par API

## 3.1. Objectif

L'objectif de ce niveau est de configurer un routeur Cisco IOS XE à l'aide des protocoles RESTCONF et NETCONF, en exploitant les modèles de données YANG.

Nous avons développé le script `routeur.py`, permettant de consulter les interfaces, de créer une interface Loopback propre à l'étudiant, de vérifier sa configuration et de la supprimer.

## 3.2. Réponses aux questions

### Question 1 : Lancez creer deux fois. Quels codes HTTP obtenez-vous, et pourquoi sont-ils différents ?

Lors des tests en Plan B, nous avons obtenu les codes simulés suivants :

- Premier appel : HTTP 201 Created, correspondant à la création d'une nouvelle ressource.
- Deuxième appel : HTTP 204 No Content, correspondant à la mise à jour d'une ressource existante sans contenu retourné.

La méthode PUT est idempotente. Plusieurs exécutions d'une même requête PUT conduisent au même état final de la ressource, sans créer plusieurs interfaces identiques.

Ces codes ont été reproduits par notre simulation locale et ne constituent pas des réponses HTTP reçues du routeur réel.

### Question 2 : PUT, PATCH ou POST pour créer une interface : quelle différence ?

- PUT : crée ou remplace une ressource à une URI déterminée. Cette méthode est idempotente.
- PATCH : modifie partiellement une ressource existante, sans remplacer nécessairement toute sa configuration.
- POST : permet notamment de créer une ressource dans une collection. Cette méthode n'est pas nécessairement idempotente.

Dans notre projet, nous utilisons PUT car le nom de l'interface et son URI sont connus à l'avance. Cette méthode permet de créer ou de mettre à jour Loopback190 sans créer de doublon.

### Question 3 : Comparez la Loopback lue en RESTCONF (JSON) et en NETCONF (XML) : est-ce le même modèle YANG ?

RESTCONF et NETCONF utilisent les mêmes modèles de données YANG pour représenter la configuration des interfaces, notamment `ietf-interfaces` et `ietf-ip`.

RESTCONF utilise ici une représentation JSON, tandis que NETCONF utilise une représentation XML.

Les informations obtenues lors de nos tests en Plan B sont identiques :

| Paramètre | RESTCONF (JSON) | NETCONF (XML) |
|---|---|---|
| Nom | Loopback190 | Loopback190 |
| Description | Projet Atlas - etudiant E90 | Projet Atlas - etudiant E90 |
| Adresse IPv4 | 10.100.90.1 | 10.100.90.1 |
| Masque | 255.255.255.255 | 255.255.255.255 |
| État administratif | Activé | Activé |

La différence concerne donc le protocole de communication et le format de représentation, et non le modèle de données utilisé.

### Question 4 : Connectez-vous en SSH au routeur et tapez show running-config interface Loopbackxxx : que voyez-vous ?

Pour notre code étudiant E90, la commande correspondante est :

```text
show running-config interface Loopback190
```

La configuration attendue est :

```text
interface Loopback190
 description Projet Atlas - etudiant E90
 ip address 10.100.90.1 255.255.255.255
end
```

Cette commande permet normalement de vérifier que la configuration effectuée par RESTCONF est également présente dans la configuration active du routeur IOS XE.

Cependant, les tentatives de connexion SSH à la sandbox Catalyst 8000v Always-On ont échoué malgré plusieurs réservations et renouvellements des identifiants.

Nous n'avons donc pas pu exécuter cette commande sur le routeur réel. La configuration présentée ci-dessus correspond au résultat théorique attendu et non à une sortie SSH effectivement obtenue.

## 3.3. Identification de l'interface de l'étudiant

Le script utilise le code étudiant défini dans le fichier `.env` et la fonction `numero_etudiant()` fournie dans `commun.py`.

Les paramètres sont calculés automatiquement :

- Code étudiant : E90.
- Numéro étudiant : 90.
- Numéro de Loopback : 100 + 90 = 190.
- Nom de l'interface : Loopback190.
- Adresse IPv4 : 10.100.90.1.
- Masque : 255.255.255.255 (/32).
- Description : Projet Atlas - etudiant E90.

Les fonctions `nom_loopback()` et `adresse_loopback()` sont définies afin de permettre leur réutilisation au niveau 5.

## 3.4. Fonctionnement du script

Le script `routeur.py` propose cinq actions :

| Action | Fonctionnement | Protocole |
|---|---|---|
| lire | Consultation du nom du routeur et de ses interfaces | RESTCONF GET |
| creer | Création ou mise à jour de la Loopback | RESTCONF PUT |
| verifier | Vérification de l'existence et de l'adresse de la Loopback | RESTCONF GET |
| netconf | Lecture de la configuration de la Loopback | NETCONF get-config |
| supprimer | Suppression de la Loopback | RESTCONF DELETE |

Lorsque le script est exécuté sans argument, il enchaîne automatiquement les actions `lire`, `creer`, `verifier` et `netconf`.

Des contrôles supplémentaires permettent d'éviter la modification ou la suppression d'une interface qui ne correspond pas à celle de l'étudiant.

L'interface GigabitEthernet1, utilisée pour l'administration du routeur, n'est jamais ciblée par les opérations d'écriture.

## 3.5. Difficultés rencontrées avec la sandbox

Le 26 décembre 2026, nous avons effectué plusieurs tentatives d'accès à la sandbox Catalyst 8000v Always-On.

Les difficultés suivantes ont été constatées :

- Échec de l'authentification SSH.
- Refus des identifiants dans l'interface WebUI.
- Réponses HTTP 404 Not Found lors des requêtes RESTCONF.
- Impossibilité d'établir une connexion TCP sur le port NETCONF 830.

Nous avons renouvelé les réservations et testé plusieurs réseaux ainsi que différents outils, notamment Postman, Python et OpenSSH.

Une tentative complémentaire a été effectuée avec une sandbox On-Demand et le client VPN OpenConnect. L'authentification VPN et la négociation du tunnel ont réussi, mais la création de l'interface réseau virtuelle sous Windows a échoué avec le message `Set up tun device failed`.

La cause exacte des difficultés rencontrées avec la sandbox Always-On n'a pas pu être confirmée.

Afin de poursuivre le projet, nous avons utilisé le mode Plan B.

## 3.6. Mise en œuvre du Plan B

Nous avons exploité les fichiers enregistrés fournis dans le dossier `planb` :

- `restconf_hostname.json`
- `restconf_interfaces.json`
- `netconf_loopback.xml`

Pour reproduire les opérations de création, de vérification et de suppression, nous avons ajouté une simulation locale persistante.

Cette simulation conserve l'état des interfaces dans le fichier temporaire `.routeur_simulation_E90.json`.

Les fichiers originaux fournis par le professeur ne sont pas modifiés. Le fichier temporaire est également exclu du suivi Git.

La réponse XML enregistrée est adaptée aux paramètres de l'étudiant E90 et à l'état simulé de la Loopback.

Toutes les opérations simulées sont explicitement identifiées dans les sorties du script.

## 3.7. Résultats des tests

| Test | Résultat observé en Plan B |
|---|---|
| Lecture du routeur | Cat8000V |
| Interfaces initiales | 4 interfaces |
| Première création | HTTP 201 simulé |
| Deuxième création | HTTP 204 simulé |
| Vérification IPv4 | Adresse conforme |
| Lecture NETCONF | XML adapté et cohérent |
| Suppression | HTTP 204 simulé |
| Vérification après suppression | Loopback190 absente |
| Deuxième suppression | Aucune erreur |
| Exécution sans argument | Quatre actions exécutées correctement |

La comparaison des interfaces avant la création et après la suppression confirme que les quatre interfaces initiales sont conservées dans la simulation.

## 3.8. Captures et preuves

| Capture | Description |
|---|---|
| `captures/niveau3/N3_01_Reservation_Catalyst8000v.PNG` | Réservation de la sandbox |
| `captures/niveau3/N3_02_Diagnostic_Connexion_Catalyst8000v.PNG` | Diagnostic des connexions RESTCONF et NETCONF |
| `captures/niveau3/N3_03_Postman_RESTCONF_Hostname_404.PNG` | Erreur RESTCONF lors de la lecture du nom |
| `captures/niveau3/N3_04_Postman_RESTCONF_Interfaces_404.PNG` | Erreur RESTCONF lors de la lecture des interfaces |
| `captures/niveau3/N3_05_WebUI_Authentification_Refusee.PNG` | Refus de l'authentification WebUI |
| `captures/niveau3/N3_06_SSH_Authentification_Refusee.PNG` | Échec de l'authentification SSH |
| `captures/niveau3/N3_07_Lecture_Interfaces_Avant_Creation.PNG` | Lecture initiale en Plan B |
| `captures/niveau3/N3_08_Creation_Loopback190.PNG` | Première création simulée |
| `captures/niveau3/N3_09_Deuxieme_Creation_Idempotence.PNG` | Test d'idempotence de PUT |
| `captures/niveau3/N3_10_Verification_Loopback190.PNG` | Vérification de l'adresse IPv4 |
| `captures/niveau3/N3_11_Lecture_NETCONF_XML.PNG` | Lecture XML en Plan B |
| `captures/niveau3/N3_12_Suppression_Loopback190.PNG` | Suppression simulée |
| `captures/niveau3/N3_13_Verification_Apres_Suppression.PNG` | Vérification finale et deuxième suppression |
| `captures/niveau3/N3_14_Execution_Automatique.PNG` | Exécution automatique des quatre actions |

## 3.9. Conclusion

Ce niveau nous a permis de mettre en œuvre les principes de configuration automatisée d'un routeur IOS XE à travers RESTCONF et NETCONF, ainsi que de comprendre l'utilisation des modèles YANG.

Les cinq actions du script ont été testées avec succès en Plan B. Nous avons également vérifié l'idempotence de PUT, la cohérence des représentations JSON et XML et la conservation des interfaces initiales dans la simulation.

En raison des difficultés d'accès à la sandbox, les opérations réelles de configuration et la vérification SSH n'ont pas pu être validées. La simulation locale constitue une solution complémentaire dont l'acceptation pour les opérations d'écriture RESTCONF reste à confirmer auprès du professeur.

