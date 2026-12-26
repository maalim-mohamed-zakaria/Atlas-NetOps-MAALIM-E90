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
