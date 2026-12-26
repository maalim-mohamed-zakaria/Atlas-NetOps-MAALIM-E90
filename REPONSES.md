# Projet NetOps Cisco : Atlas Distribution

**Niveau 0 : Découverte avec Postman**

**Réalisé par :** MAALIM Mohamed Zakaria  
**Code étudiant :** E90  
**Filière :** GSR2, ENSA Tanger

## 1. Réponses aux questions

### Question 1 : Quelle méthode HTTP sert à obtenir le jeton ? Pourquoi pas GET ?

La méthode HTTP POST est utilisée pour obtenir le jeton d'authentification auprès de Catalyst Center.

Cette méthode permet de soumettre une demande d'authentification au serveur afin qu'il génère un jeton. La méthode GET est principalement destinée à la consultation de ressources existantes, et non à la génération d'un nouveau jeton.

L'authentification initiale repose sur le mécanisme Basic Auth.

### Question 2 : Dans quel en-tête le jeton est-il ensuite envoyé ? Que se passe-t-il quand il expire ?

Le jeton est transmis dans l'en-tête HTTP `X-Auth-Token`.

Dans Postman, sa valeur est récupérée à partir de la variable `dnac_token`.

Lorsque le jeton expire, le serveur refuse les requêtes authentifiées et renvoie le code HTTP 401 Unauthorized.

Cette situation a été rencontrée durant nos manipulations. Pour la résoudre, nous avons exécuté une nouvelle fois la requête d'authentification afin de renouveler le jeton.

### Question 3 : Combien d'équipements compte le campus ? Lesquels sont injoignables ?

L'interrogation de l'API d'inventaire de Catalyst Center a permis d'identifier quatre équipements réseau.

Les quatre équipements présentent un état de joignabilité `Reachable`.

Aucun équipement n'est donc injoignable au moment de notre interrogation.

### Question 4 : Quel code renvoie la requête sans jeton, et que signifie-t-il ?

La requête envoyée volontairement sans jeton d'authentification renvoie le code HTTP 401 Unauthorized.

Ce code indique que le client ne dispose pas d'une authentification valide pour accéder à la ressource demandée.

La réponse JSON obtenue est :

```json
{
    "message": "Unauthorized"
}
```

Ce résultat confirme le fonctionnement du mécanisme de contrôle d'accès de Catalyst Center.

### Question 5 : Que signifient les codes 200, 201, 204, 401 et 404 ?

| Code HTTP | Signification | Description |
|---|---|---|
| 200 | OK | La requête a été traitée avec succès. |
| 201 | Created | Une nouvelle ressource a été créée. |
| 204 | No Content | La requête a réussi sans contenu dans le corps de la réponse. |
| 401 | Unauthorized | L'authentification est absente, invalide ou expirée. |
| 404 | Not Found | La ressource demandée est introuvable. |

### Question 6 : Dans le JSON de la requête 2, quelle clé contient la liste des équipements ? Citez trois champs d'un équipement.

La clé `response` contient la liste des équipements réseau retournés par Catalyst Center.

Trois champs observés dans la réponse sont :

- `hostname` : nom de l'équipement.
- `softwareVersion` : version du système d'exploitation.
- `reachabilityStatus` : état de joignabilité de l'équipement.

Par exemple, l'équipement `sw1` est un commutateur Cisco Catalyst 9000 virtuel, dont l'état de joignabilité est Reachable.

## 2. Description détaillée d'une requête réussie

### Requête : Lister les équipements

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

## 3. Preuves expérimentales

| Figure | Description | Fichier |
|---|---|---|
| 0.1 | Obtention du jeton d'authentification | captures/niveau0/N0_01_Obtention_jeton.png |
| 0.2 | Validation du test d'authentification | captures/niveau0/N0_02_Test_Authentification.PNG |
| 0.3 | Récupération de la liste des équipements | captures/niveau0/N0_03_Liste_Equipements.PNG |
| 0.4 | Erreur volontaire HTTP 401 sans jeton | captures/niveau0/N0_04_Erreur_401.PNG |
| 0.5 | Filtrage de l'équipement sw1 par hostname | captures/niveau0/N0_05_Filtrage_Hostname.PNG |

## 4. Conclusion

Les manipulations réalisées avec Postman ont permis de comprendre le fonctionnement des API REST de Cisco Catalyst Center, notamment l'authentification par jeton, la consultation de l'inventaire réseau, le filtrage des équipements et l'interprétation des codes HTTP.

Les requêtes ont été exécutées sur la sandbox réelle de Cisco DevNet, sans recours au Plan B.

Ces résultats constituent la base du développement du script Python d'inventaire prévu au niveau 1.