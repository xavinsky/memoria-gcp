---
title: Sensitive Data Protection
subgroup: IAM et sécurité
icon: categories/security-identity
aka: Cloud DLP
schema:
  size: [760, 320]
  zones:
    - {label: Organisation, x: 195, y: 16, w: 553, h: 290}
  nodes:
    app: {label: Application, sub: "content.deidentify", external: true, x: 8, y: 250, w: 175}
    bq: {label: BigQuery, sub: "tables profilées", icon: produits/bigquery, x: 215, y: 30, w: 210}
    gcs: {label: Cloud Storage, sub: "objets inspectés", icon: produits/cloud-storage, x: 215, y: 120, w: 210}
    sql: {label: Cloud SQL, sub: "instances profilées", icon: produits/cloud-sql, x: 215, y: 210, w: 210}
    scc: {label: Security Command Center, sub: "résultats", icon: produits/security-command-center, x: 460, y: 30, w: 250}
    sdp: {label: Sensitive Data Protection, sub: "infoTypes, jobs", icon: categories/security-identity, focus: true, x: 460, y: 130, w: 250, h: 64}
  flows:
    - {from: bq, to: sdp, text: "La découverte profile en continu les tables de l'organisation : chaque colonne reçoit un infoType probable, un niveau de sensibilité et un niveau de risque, les données étant traitées dans leur région."}
    - {from: gcs, to: sdp, to_offset: -14, text: "Un job d'inspection parcourt un bucket et signale chaque occurrence trouvée, avec son emplacement exact et une probabilité."}
    - {from: sql, to: sdp, to_offset: 14, text: "Les instances Cloud SQL, une fois leurs informations de connexion fournies, sont profilées par table et par colonne, et un profil de projet agrège les métriques."}
    - {from: app, to: sdp, from_side: right, to_side: bottom, text: "Une application appelle content.deidentify en synchrone pour masquer, remplacer par un jeton réversible ou décaler les dates avant d'enregistrer la charge utile."}
    - {from: sdp, to: scc, text: "Les profils et les résultats de jobs se publient dans Security Command Center ; une notification Pub/Sub peut alimenter une chaîne de remédiation."}
captures:
  - image: https://docs.cloud.google.com/static/sensitive-data-protection/docs/images/column-data-profiles.png
    page: https://docs.cloud.google.com/sensitive-data-protection/docs/data-profiles
    legende: "Profils de colonnes d'une table : infoType détecté, sensibilité et niveau de risque pour chaque champ"
docs:
  Page produit: https://cloud.google.com/security/products/dlp
  Documentation: https://docs.cloud.google.com/sensitive-data-protection/docs
  Vue d'ensemble: https://docs.cloud.google.com/sensitive-data-protection/docs/sensitive-data-protection-overview
  Profils de données: https://docs.cloud.google.com/sensitive-data-protection/docs/data-profiles
  Liste des infoTypes: https://docs.cloud.google.com/sensitive-data-protection/docs/infotypes-reference
  Inspecter un stockage: https://docs.cloud.google.com/sensitive-data-protection/docs/inspecting-storage
  Déclencheurs de jobs: https://docs.cloud.google.com/sensitive-data-protection/docs/creating-job-triggers
  Dé-identification: https://docs.cloud.google.com/sensitive-data-protection/docs/deidentify-sensitive-data
  Transformations: https://docs.cloud.google.com/sensitive-data-protection/docs/transformations-reference
  Analyse du risque de ré-identification: https://docs.cloud.google.com/sensitive-data-protection/docs/concepts-risk-analysis
  API REST: https://docs.cloud.google.com/sensitive-data-protection/docs/reference/rest
  Client Python: https://docs.cloud.google.com/python/docs/reference/dlp/latest
  Quotas et limites: https://docs.cloud.google.com/sensitive-data-protection/limits
  Tarifs: https://cloud.google.com/sensitive-data-protection/pricing
  Notes de version: https://docs.cloud.google.com/sensitive-data-protection/docs/release-notes
---

## Ce que c'est

Un service de classification et de transformation de données sensibles, appelé aussi bien sur des dépôts au repos que sur un flux applicatif. Il repose sur une bibliothèque de plus de cent cinquante **infoTypes** — numéro de sécurité sociale français, IBAN, carte bancaire, nom, adresse e-mail, identifiant médical — complétée par des détecteurs personnalisés (dictionnaire, expression régulière, mot-clé de proximité). L'API sous-jacente s'appelle toujours **Cloud Data Loss Prevention**.

- **Découverte.** Un service continu qui **profile** les ressources d'un projet, d'un dossier ou d'une organisation et produit des métriques par table, par colonne et par bucket : infoTypes prédits, **sensibilité**, **risque de données**, date du dernier profil. Une configuration de scan désigne le périmètre, les infoTypes, la fréquence et les actions de fin. Les données sont traitées dans leur région ; la découverte couvre [BigQuery](#bigquery), [Cloud SQL](#cloud-sql), [Cloud Storage](#cloud-storage) et d'autres dépôts.
- **Inspection.** Un examen approfondi d'une ressource donnée, qui rend la **position exacte** de chaque occurrence et un niveau de probabilité. Trois formes : le **job d'inspection** sur un dépôt Google Cloud, le **job hybride** qui accepte des données envoyées depuis n'importe quelle source (base sur site, autre cloud), et l'appel synchrone `content.inspect` qui renvoie directement le résultat sans rien conserver.
- **Dé-identification.** Une palette de transformations : masquage par caractère, occultation, remplacement par l'infoType, **regroupement en intervalles**, **décalage de dates** cohérent par entité, **hachage cryptographique**, et **tokenisation** — déterministe ou préservant le format, réversible avec une clé [Cloud KMS](#cloud-kms). Elle s'applique à un flux (`content.deidentify`) ou à une copie de données Cloud Storage produite par un job.
- **Analyse du risque de ré-identification.** Sur des tables BigQuery, le calcul des métriques classiques — k-anonymat, l-diversité, k-map, δ-présence — pour savoir si un jeu prétendument anonyme peut être recroisé. Utile avant la dé-identification pour choisir la stratégie, et après pour la vérifier.
- **Restitution.** Les résultats s'enregistrent dans une table BigQuery, se publient dans **Pub/Sub**, et remontent dans [Security Command Center](#security-command-center) où ils pondèrent les chemins d'attaque.
- **Facturation** au volume inspecté et transformé, avec des tarifs distincts pour les jobs sur stockage, les jobs hybrides et les appels `content.*` (1 Ko minimum par requête). La découverte se paie à la consommation (volume profilé) ou par abonnement.

> [!TIP]
> La découverte est le bon point d'entrée : elle dit *où* se trouvent les données sensibles à l'échelle de l'organisation, pour un coût bien inférieur à une inspection exhaustive. L'inspection ne sert qu'ensuite, sur les ressources que le profil a signalées.

## À quoi ça sert

- Cartographier les données personnelles d'un patrimoine hérité : savoir quelles tables et quels buckets en contiennent, sans lancer d'inspection généralisée.
- Nettoyer un flux avant stockage — formulaires, journaux applicatifs, transcriptions, invites envoyées à un modèle — en supprimant les identifiants au passage.
- Préparer un jeu de données pour l'analyse ou l'entraînement : pseudonymiser les identifiants directs, décaler les dates, regrouper les âges, puis vérifier le k-anonymat obtenu.
- Tokeniser un numéro de carte ou de client de façon réversible, pour que les traitements en aval travaillent sur un jeton et que seul un service habilité puisse revenir à la valeur.
- Prouver la conformité à un auditeur : le profil continu montre ce qui est présent et où, à la date du dernier calcul ; pour en garder l'historique, enregistrer les profils dans BigQuery.
- Alimenter une chaîne de remédiation automatique — retrait d'un accès public, ajout d'une étiquette de règle, ouverture d'un ticket — à partir des résultats les plus graves.

**À éviter** comme unique barrière d'accès : identifier une donnée sensible ne la protège pas, ce sont [IAM](#cloud-iam), les étiquettes de règle BigQuery et [VPC Service Controls](#vpc-service-controls) qui décident qui la lit. À éviter aussi comme classificateur infaillible : les détecteurs rendent une probabilité, pas une certitude, et un infoType mal calibré produit des faux positifs en masse — les détecteurs personnalisés et les règles d'exclusion sont indispensables sur des données métier. Enfin, inspecter systématiquement des volumes massifs coûte cher : l'échantillonnage et la découverte existent pour ça.

## Alternatives en logiciel libre

- **Presidio** (MIT) : détection et anonymisation de données personnelles dans du texte et des images, avec reconnaissance par modèle et par règles — l'équivalent libre le plus complet, extensible par détecteurs personnalisés.
- **ARX Data Anonymization Tool** (Apache 2.0) : anonymisation de tables avec calcul du k-anonymat, de la l-diversité et de la t-proximité, et arbitrage entre risque et utilité.
- [!SOMMEIL] **Amnesia** (BSD 3 clauses) : outil d'anonymisation de données tabulaires et de données à valeurs ensemblistes, publié par un projet de recherche européen.
- **spaCy** (MIT) avec un modèle de reconnaissance d'entités nommées : détection d'identifiants dans du texte libre, en bibliothèque plutôt qu'en service.
- [!SOMMEIL] **scrubadub** (Apache 2.0) : nettoyage d'identifiants personnels dans du texte, par détecteurs et remplacement.
- **DataFog** (MIT) : bibliothèque Python de détection et de masquage de données personnelles, par expressions régulières avec reconnaissance d'entités en option ; utilisable dans un pipeline ou devant une application à base de LLM.
- **Apache Ranger** (Apache 2.0) : pour la partie masquage à la lecture — politiques de masquage de colonnes appliquées par le moteur de requête plutôt que par transformation préalable.
