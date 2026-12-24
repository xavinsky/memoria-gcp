---
title: Lakehouse
subgroup: Analytique
icon: categories/data-analytics
aka: BigLake (BigLake metastore pour le catalogue)
schema:
  size: [760, 300]
  zones:
    - {label: Projet GCP, x: 16, y: 16, w: 520, h: 268}
  nodes:
    bq: {label: BigQuery, sub: "SQL, tables gérées", icon: produits/bigquery, x: 40, y: 40, w: 210}
    spark: {label: Managed Spark, sub: lecture et écriture, icon: categories/data-analytics, x: 290, y: 40, w: 210}
    ext: {label: Moteurs externes, sub: "Trino, Flink, Spark", external: true, x: 576, y: 40, w: 170}
    lh: {label: Lakehouse, sub: catalogue Iceberg REST, icon: categories/data-analytics, focus: true, x: 150, y: 124, w: 240, h: 70}
    gcs: {label: Cloud Storage, sub: "fichiers Parquet, Iceberg", icon: produits/cloud-storage, x: 150, y: 214, w: 240}
  flows:
    - {from: gcs, to: lh, text: "Les données restent en fichiers Apache Iceberg dans les buckets ; le catalogue n'en gère que les métadonnées"}
    - {from: lh, to: bq, from_side: top, from_offset: -60, text: "BigQuery lit les tables du catalogue en SQL, sous la forme projet.catalogue.espace.table ; l'écriture est en préversion"}
    - {from: lh, to: spark, from_side: top, from_offset: 60, text: "Managed Service for Apache Spark utilise le catalogue comme metastore de ses jobs"}
    - {from: ext, to: lh, from_side: bottom, to_side: right, text: "Un moteur open source s'authentifie sur le point de terminaison Iceberg REST et voit les mêmes tables"}
    - {from: lh, to: gcs, control: true, from_side: bottom, from_offset: 60, to_side: top, to_offset: 60, text: "La gestion des tables, en option et en préversion, compacte les fichiers, expire les instantanés et supprime les fichiers orphelins"}
docs:
  Page produit: https://cloud.google.com/products/lakehouse
  Documentation: https://docs.cloud.google.com/lakehouse/docs
  Présentation: https://docs.cloud.google.com/lakehouse/docs/introduction
  Concepts clés: https://docs.cloud.google.com/lakehouse/docs/key-concepts
  Point de terminaison Iceberg REST: https://docs.cloud.google.com/lakehouse/docs/about-iceberg-rest-catalog-endpoint
  API REST: https://docs.cloud.google.com/lakehouse/docs/reference/rest
  Commandes gcloud: https://docs.cloud.google.com/sdk/gcloud/reference/biglake
  Bibliothèques clientes: https://docs.cloud.google.com/lakehouse/docs/reference/libraries
  Client Python: https://docs.cloud.google.com/python/docs/reference/biglake/latest
  Quotas et limites: https://docs.cloud.google.com/lakehouse/docs/quotas
  Tarifs Lakehouse: https://cloud.google.com/products/lakehouse/pricing
  Tarifs BigQuery: https://cloud.google.com/bigquery/pricing
  Tarifs Cloud Storage: https://cloud.google.com/storage/pricing
  Notes de version: https://docs.cloud.google.com/lakehouse/docs/release-notes
---

## Ce que c'est

Couche de **catalogue et de gestion de tables ouvertes** au-dessus de Cloud Storage : les données restent dans des fichiers ouverts, au premier rang des tables **Apache Iceberg**, et plusieurs moteurs les lisent et les écrivent sans copie ni synchronisation de métadonnées.

- **Catalogue d'exécution Lakehouse** (*Lakehouse runtime catalog*) : service de métadonnées serverless, source de vérité unique pour les tables. Il s'expose de trois façons : le **point de terminaison Apache Iceberg REST** (la voie standard, pour Spark, Flink, Trino), un **point de terminaison Hive** pour les charges qui attendent une interface de metastore Hive, et [!DECONSEILLE] un catalogue Iceberg adossé directement à BigQuery, ancienne intégration gardée pour l'existant (préférer le point de terminaison REST).
- **Séparation stockage / calcul** : le stockage est celui de Cloud Storage, le calcul celui du moteur qui interroge. Depuis BigQuery, une table se nomme `PROJECT_ID.CATALOG.NAMESPACE.TABLE` ; un moteur open source désigne l'entrepôt (*warehouse*) d'un catalogue à plusieurs buckets par `bl://projects/PROJECT_ID/catalogs/CATALOG_ID`.
- **Types de tables** : tables Iceberg du catalogue, créées depuis un moteur open source (lecture et écriture par ces moteurs, lecture par BigQuery, dont l'écriture est en préversion) ; tables Iceberg gérées par BigQuery, qui prend en charge la disposition des fichiers et l'optimisation ; tables Hive et Spark (Parquet, ORC, Avro, Delta Lake) servies par le point de terminaison Hive, en lecture seule depuis BigQuery ; tables natives BigQuery rattachées au catalogue ; tables externes, hors du catalogue, en lecture seule depuis BigQuery.
- **Fonctions de table Iceberg** : évolution du schéma sans réécriture (le partitionnement n'évolue pas sur les tables gérées par BigQuery), *time travel* vers un instantané ou une date (limité à 7 jours depuis BigQuery), mise en cache des métadonnées pour les tables externes BigQuery, compactage et ramasse-miettes automatiques sur les tables gérées par BigQuery et, en option en préversion, sur les tables du catalogue.
- **Sécurité et gouvernance** : *credential vending* — le catalogue délivre au moteur des jetons courts, limités aux chemins nécessaires à la requête — contrôle d'accès IAM et par table, sécurité par ligne et masquage de colonne depuis BigQuery, et enregistrement automatique des tables dans Knowledge Catalog pour la traçabilité et la recherche.
- **Accès aux données d'autres clouds** (*cross-cloud data access*) : des catalogues fédérés synchronisent les métadonnées de catalogues externes (AWS Glue, Databricks Unity Catalog, Snowflake Horizon, SAP BDC, Workday) pour interroger ces données sans les déplacer, avec un cache facultatif des fichiers distants qui réduit la sortie réseau.
- **Facturation** : le catalogue facture les métadonnées stockées au-delà de 1 Gio par mois (à partir de 0,04 $ par Gio et par mois) et les opérations au-delà de la franchise mensuelle (environ 5 000 écritures, à partir de 6 $ le million, et 50 000 lectures, à partir de 0,90 $ le million). La gestion automatique des tables se paie en DCU (à partir de 0,12 $ l'heure). S'ajoutent le stockage Cloud Storage, le calcul du moteur qui exécute la requête et, pour des données distantes, les frais de sortie du fournisseur.

## À quoi ça sert

- Construire un *lakehouse* ouvert : une seule copie des données en Iceberg sur Cloud Storage, interrogée par [BigQuery](#bigquery), [Spark](#managed-service-for-apache-spark), Flink ou Trino.
- Remplacer un metastore Hive autogéré par un service managé pour des jobs Spark ou Hive. L'interface Hive n'est couverte qu'en partie (ni transactions, ni fonctions définies par l'utilisateur, ni Kerberos).
- Organiser un entrepôt en couches (brut, nettoyé, exposé) où BigQuery sert surtout la couche exposée.
- Interroger des données restées chez un autre fournisseur ou dans un autre catalogue, sans migration.

**À éviter** quand les données n'ont qu'un seul consommateur et qu'il s'agit de BigQuery : les tables natives BigQuery sont plus simples et plus rapides (voir [Choisir une base de données](#choisir-une-base)). À éviter aussi pour du transactionnel à faible latence : Iceberg est un format analytique, les écritures se font par instantanés.

> [!WARNING]
> Les interfaces ne portent pas le nom du produit : les API, les bibliothèques clientes, les commandes `gcloud` et les rôles IAM s'appellent `biglake`, et le catalogue d'exécution apparaît sous le nom `BigLake metastore` dans une partie des messages et des paramètres.

## Alternatives en logiciel libre

- **Apache Iceberg** : le format de table lui-même, indépendant de tout fournisseur ; c'est le format principal de Lakehouse.
- **Apache Polaris** et **Project Nessie** : catalogues Iceberg REST autogérés, Nessie ajoutant un versionnement par branches à la Git (son interface REST est encore expérimentale).
- **Apache Gravitino** : catalogue de métadonnées fédéré au-dessus de plusieurs sources et formats.
- **Apache Hive Metastore** : le metastore historique, encore attendu par beaucoup d'outils.
- **Trino** : moteur SQL distribué qui interroge les tables Iceberg d'un catalogue partagé.
- **Apache Hudi**, **Delta Lake** : formats de tables concurrents d'Iceberg, avec mises à jour et *time travel*.
