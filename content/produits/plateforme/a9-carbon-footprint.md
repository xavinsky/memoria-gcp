---
title: Carbon Footprint
subgroup: Exploitation
icon: categories/management-tools
schema:
  size: [760, 320]
  zones:
    - {label: Compte de facturation, x: 8, y: 16, w: 640, h: 288}
  nodes:
    svc: {label: Services consommés, sub: "calcul, stockage, réseau", x: 28, y: 44, w: 175}
    region: {label: Région, sub: "mix électrique local", x: 28, y: 130, w: 150}
    dash: {label: Tableau de bord, sub: "tCO2e par mois", icon: categories/management-tools, x: 270, y: 36, w: 180}
    cf: {label: Carbon Footprint, sub: "scopes 1, 2 et 3", icon: categories/management-tools, focus: true, x: 270, y: 110, w: 190, h: 64}
    bq: {label: BigQuery, sub: "table carbon_footprint", icon: produits/bigquery, x: 270, y: 224, w: 190}
    looker: {label: Data Studio, sub: "suivi mensuel", icon: produits/looker, x: 490, y: 224, w: 150}
    rse: {label: Rapport RSE, sub: "bilan annuel", external: true, x: 650, y: 110, w: 104}
  flows:
    - {from: svc, to: cf, text: "La consommation de chaque service est convertie en énergie, puis en émissions, au prorata de la part d'infrastructure attribuable à la charge."}
    - {from: region, to: cf, text: "L'intensité carbone du réseau électrique de la région et l'efficacité énergétique du centre de données entrent dans le calcul."}
    - {from: cf, to: dash, text: "Le tableau de bord du compte de facturation répartit les émissions par mois et par région, et aussi par projet et par service dans la vue basée sur la localisation."}
    - {from: cf, to: bq, text: "Un transfert planifié alimente chaque mois la table partitionnée carbon_footprint, avec les trois scopes du protocole GHG."}
    - {from: bq, to: looker, text: "Les données alimentent un suivi périodique, croisé avec la dépense et avec l'activité réelle de l'entreprise."}
    - {from: looker, to: rse, text: "Le résultat consolidé rejoint le reporting extra-financier de l'organisation."}
docs:
  Page produit: https://cloud.google.com/carbon-footprint
  Documentation: https://docs.cloud.google.com/carbon-footprint/docs/view-carbon-data
  Méthodologie: https://docs.cloud.google.com/carbon-footprint/docs/methodology
  Export vers BigQuery: https://docs.cloud.google.com/carbon-footprint/docs/export
  Schéma des données: https://docs.cloud.google.com/carbon-footprint/docs/data-schema
  Services couverts: https://docs.cloud.google.com/carbon-footprint/docs/covered-services
  Tableau de bord personnalisé: https://docs.cloud.google.com/carbon-footprint/docs/custom-dashboard
  Contrôle des accès: https://docs.cloud.google.com/carbon-footprint/docs/iam
  API: https://docs.cloud.google.com/carbon-footprint/docs/api
  Problèmes connus: https://docs.cloud.google.com/carbon-footprint/docs/issues
  Notes de version: https://docs.cloud.google.com/carbon-footprint/docs/release-notes
---

## Ce que c'est

Rapport d'émissions de gaz à effet de serre associé à l'usage de Google Cloud, rattaché à un **compte de facturation**. Il ne mesure pas les charges du client : Google suit la consommation électrique de ses machines, puis répartit les émissions de son infrastructure entre les clients selon leur usage de chaque SKU, selon une méthodologie publiée et alignée sur le **GHG Protocol**.

- **Trois scopes.** Le **scope 1** couvre les combustibles brûlés sur site et les fuites de fluides frigorigènes des centres de données, le **scope 2** l'électricité achetée, le **scope 3** la chaîne de valeur, dont la fabrication et le transport du matériel. Le scope 2 est donné sous deux formes : **basé sur le marché** (tenant compte des contrats d'achat d'énergie renouvelable) et **basé sur la localisation** (intensité carbone réelle du réseau électrique régional).
- **Ce qui entre dans le calcul.** La consommation de chaque service, la part d'infrastructure qui lui est attribuable, l'efficacité énergétique du centre de données et l'intensité carbone du réseau de la région, heure par heure pour le calcul basé sur la localisation, avec des facteurs annuels pour le calcul basé sur le marché. Le choix de la région pèse donc directement sur le résultat, à charge identique.
- **Granularité.** Mois, projet, service et région, en tonnes équivalent CO2 (tCO2e) dans le tableau de bord, en kilogrammes (kgCO2e) dans l'export. La ventilation par projet et par service n'apparaît dans le tableau de bord que dans la vue basée sur la localisation. Chaque ligne de l'export porte la version du modèle de calcul utilisé.
- **Délai.** Les données d'un mois deviennent disponibles jusqu'à 21 jours après sa fin. Ce n'est pas un indicateur d'exploitation courante.
- **Export.** Un transfert planifié par BigQuery Data Transfer Service alimente une table `carbon_footprint`, partitionnée par mois, dans le jeu de données choisi ; les données d'un mois sont exportées le 15 du mois suivant. Un remplissage rétroactif permet de remonter jusqu'à janvier 2021.
- **Accès.** La lecture demande la permission `billing.accounts.getCarbonInformation` sur le compte de facturation (le tableau de bord exige aussi `billing.accounts.list` et `billing.accounts.get`). Le rôle `roles/billing.carbonViewer` les donne sans ouvrir l'accès aux coûts.
- **Périmètre.** Seuls les services couverts sont comptabilisés ; la [liste](https://docs.cloud.google.com/carbon-footprint/docs/covered-services) évolue, avec des ajouts et des retraits. Apigee, AppSheet, Google Security Operations et Looker n'y sont pas.
- **Facturation.** Le rapport et son export sont gratuits ; seuls le stockage et les requêtes [BigQuery](#bigquery) sur les données exportées sont facturés.

> [!TIP]
> Le levier le plus immédiat n'est pas de consommer moins mais de consommer ailleurs : à charge égale, l'écart d'intensité carbone entre deux régions Google Cloud se compte en facteurs, pas en pourcentages. Le comparer avant de choisir une région coûte moins cher que de migrer ensuite.

## À quoi ça sert

- Alimenter un bilan d'émissions d'entreprise avec une source rattachée au fournisseur plutôt qu'à une estimation maison.
- Justifier le déplacement d'un traitement par lots vers une région moins carbonée. Pour comparer des régions avant d'y placer une charge, Google publie leur [intensité carbone et leur part d'énergie décarbonée](https://cloud.google.com/sustainability/region-carbon).
- Attribuer les émissions à une équipe ou à un produit, en s'appuyant sur le même découpage par projet que la facturation.
- Suivre l'effet d'une optimisation d'infrastructure (arrêt de ressources inutilisées, redimensionnement) sur les émissions et non seulement sur la facture.
- Répondre à une demande de reporting extra-financier avec une série mensuelle historisée dans [BigQuery](#bigquery).

**À éviter** comme instrument de pilotage au jour le jour : la donnée arrive avec trois semaines de retard et au pas mensuel, ce qui exclut toute boucle de rétroaction courte. À éviter aussi comme bilan carbone complet d'un système d'information : le périmètre s'arrête aux services Google Cloud couverts : ni les postes de travail, ni les réseaux d'accès, ni les équipements sur site, ni les fournisseurs tiers n'y figurent. Enfin, les chiffres sont des estimations issues d'un modèle d'allocation, non certifiées par un tiers, et une révision du modèle peut modifier les valeurs : ils servent à comparer des périodes et des régions, mais ne se confrontent pas terme à terme à ceux d'un autre fournisseur, dont la méthodologie diffère.

## Alternatives en logiciel libre

- **Cloud Carbon Footprint** (Apache 2.0) : outil de Thoughtworks qui estime les émissions à partir des exports de facturation de Google Cloud, AWS et Azure, avec une méthodologie publiée : l'équivalent le plus direct, avec un calcul commun aux trois fournisseurs.
- **Kepler** (Apache 2.0) : lit les compteurs d'énergie matériels (Intel RAPL) et les répartit entre pods Kubernetes selon leur temps CPU, en métriques Prometheus. Part d'une mesure électrique sur la machine, là où Carbon Footprint fournit des émissions allouées.
- **Scaphandre** (Apache 2.0) : agent de mesure de consommation électrique par processus sur une machine physique ; dans une machine virtuelle, il faut que l'hôte lui expose les mesures.
- **Green Metrics Tool** (AGPL v3) : banc de mesure de la consommation d'une application conteneurisée sur un scénario reproductible.
- **Boavizta** (AGPL v3) : API qui estime les impacts environnementaux du matériel, fabrication comprise, soit la partie scope 3 que les mesures d'énergie ne couvrent pas.
- **Electricity Maps** (AGPL v3 pour le dépôt) : publie les collecteurs (*parsers*) de données électriques de sa plateforme, source des facteurs horaires de Carbon Footprint. La plateforme de données d'intensité carbone est une offre commerciale.
