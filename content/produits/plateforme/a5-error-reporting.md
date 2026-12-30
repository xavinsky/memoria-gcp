---
title: Error Reporting
subgroup: Exploitation
icon: categories/observability
aka: Stackdriver Error Reporting
schema:
  size: [760, 330]
  zones:
    - {label: Projet GCP, x: 8, y: 16, w: 576, h: 298}
  nodes:
    run: {label: Cloud Run, sub: "exception non gérée", icon: produits/cloud-run, x: 28, y: 44, w: 180}
    gke: {label: GKE, sub: "journal JSON structuré", icon: produits/gke, x: 28, y: 128, w: 190}
    api: {label: Bibliothèque cliente, sub: "report() explicite", icon: categories/observability, x: 28, y: 212, w: 206}
    log: {label: Cloud Logging, sub: "entrée avec trace de pile", icon: categories/observability, x: 272, y: 86, w: 210}
    er: {label: Error Reporting, sub: "groupes d'erreurs", icon: categories/observability, focus: true, x: 272, y: 196, w: 180, h: 64}
    notif: {label: Astreinte, sub: "e-mail, Slack, mobile", external: true, x: 606, y: 196, w: 150}
  flows:
    - {from: run, to: log, text: "L'exception non gérée d'un service managé part sur stderr avec sa trace de pile et devient une entrée de journal."}
    - {from: gke, to: log, text: "Une application qui écrit du JSON place sa trace dans le champ stack_trace, exception ou message."}
    - {from: log, to: er, text: "Error Reporting relit en continu les entrées qui portent une trace de pile et les regroupe par cause plutôt que par occurrence."}
    - {from: api, to: er, text: "Une bibliothèque cliente peut aussi appeler directement l'API quand l'erreur est rattrapée dans le code ; l'API écrit elle-même l'entrée dans Cloud Logging."}
    - {from: er, to: notif, text: "Un groupe qui apparaît, ou qui repart après avoir été marqué résolu, notifie les canaux Cloud Monitoring déclarés."}
captures:
  - image: https://docs.cloud.google.com/static/error-reporting/images/errors-overview-filtering.png
    page: https://docs.cloud.google.com/error-reporting/docs/viewing-errors
    legende: "Liste des groupes d'erreurs : état de résolution, histogramme et nombre d'occurrences, ressource d'origine"
docs:
  Documentation: https://docs.cloud.google.com/error-reporting/docs
  Mise en place: https://docs.cloud.google.com/error-reporting/docs/setup
  Consulter les erreurs: https://docs.cloud.google.com/error-reporting/docs/viewing-errors
  Regroupement des erreurs: https://docs.cloud.google.com/error-reporting/docs/grouping-errors
  Format des messages d'erreur: https://docs.cloud.google.com/error-reporting/docs/formatting-error-messages
  Notifications: https://docs.cloud.google.com/error-reporting/docs/notifications
  API REST: https://docs.cloud.google.com/error-reporting/reference/rest
  Bibliothèques clientes: https://docs.cloud.google.com/error-reporting/docs/reference/libraries
  Quotas et limites: https://docs.cloud.google.com/error-reporting/quotas
  Tarifs: https://cloud.google.com/products/observability/pricing
  Notes de version: https://docs.cloud.google.com/error-reporting/docs/release-notes
---

## Ce que c'est

Agrégateur d'erreurs applicatives de **Google Cloud Observability**, le nom d'ensemble qui réunit [Cloud Monitoring](#cloud-monitoring), [Cloud Logging](#cloud-logging), [Cloud Trace](#cloud-trace), Error Reporting, [Cloud Profiler](#cloud-profiler) et [Managed Service for Prometheus](#managed-service-for-prometheus). Il lit en continu les journaux, repère les exceptions et les rassemble en **groupes d'erreurs** : une ligne par cause, pas une ligne par occurrence.

- **Regroupement.** Avec une trace de pile, la clé est le type d'exception et les cinq cadres les plus hauts (hors bibliothèques publiques) ; sans trace, le message (trois premiers mots) et le nom de la fonction. Un groupe porte son premier et son dernier exemplaire, son nombre d'occurrences dans le temps, les versions et les ressources touchées.
- **Deux voies d'entrée.** Le plus souvent, rien à faire : toute entrée de journal contenant une trace de pile (ou un événement `ReportedErrorEvent` bien formé) est reprise, sauf si son bucket est chiffré par CMEK ou si Assured Workloads est activé. Pour un message texte sans trace, on force le traitement en posant `@type` à `type.googleapis.com/google.devtools.clouderrorreporting.v1beta1.ReportedErrorEvent`. L'autre voie est l'appel explicite de l'**API Error Reporting** depuis une bibliothèque cliente, utile quand l'exception est rattrapée et ne remonte pas aux journaux ; chaque appel écrit une entrée dans Cloud Logging.
- **Champs utiles.** Dans une charge utile JSON, la trace se place dans `stack_trace`, `exception` ou `message`, évalués dans cet ordre. `serviceContext.service` et `serviceContext.version` séparent les services et les versions (`service` est obligatoire dans un `ReportedErrorEvent`) ; à défaut de trace de pile, `context.reportLocation` (fichier, ligne, fonction) tient lieu de localisation.
- **Couverture.** Go, Java, Node.js, PHP, Python, Ruby, .NET et Rust (`std::backtrace`, avec `RUST_BACKTRACE=1` et les symboles de débogage), sur App Engine standard et flexible, les fonctions Cloud Run, [Cloud Run](#cloud-run), [Compute Engine](#compute-engine), [GKE](#gke), Amazon EC2 et Apps Script. Pour les applications mobiles Android et iOS, Google renvoie vers Firebase Crashlytics.
- **Cycle de vie.** Un groupe est **ouvert**, **pris en compte** (*acknowledged*), **résolu** ou **mis en sourdine** (ses exemplaires ne sont alors ni enregistrés ni notifiés). Un exemplaire qui survient dans un groupe résolu le rouvre automatiquement : c'est ce qui signale une régression.
- **Notifications** par les **canaux de notification** de [Cloud Monitoring](#cloud-monitoring) : e-mail, application mobile de la console, Slack, webhook. Elles portent sur l'apparition d'un groupe ou la réouverture d'un groupe résolu, pas sur un seuil.
- **Facturation.** Error Reporting n'est pas facturé ; seule l'ingestion des journaux correspondants l'est, côté [Cloud Logging](#cloud-logging).

> [!TIP]
> Renseigner `serviceContext.version` avec la version déployée transforme la liste des groupes en tableau de bord de livraison : une erreur qui n'apparaît que sur la dernière version se voit immédiatement, et le marquage « résolu » devient un vrai suivi.

## À quoi ça sert

- Voir d'un coup d'œil les erreurs nouvelles après une mise en production, au lieu de fouiller les journaux.
- Hiérarchiser les corrections par nombre d'occurrences et par nombre d'utilisateurs touchés, plutôt que par ordre d'arrivée.
- Détecter une régression : un groupe marqué résolu qui se rouvre tout seul.
- Alerter l'astreinte à la première apparition d'une erreur, sans attendre qu'un seuil de taux d'erreur soit franchi.
- Relier une erreur à son contexte : entrée de journal d'origine, trace distribuée, version du service.

**À éviter** comme outil de suivi de taux d'erreur : Error Reporting compte des occurrences, il ne calcule pas de ratio ni de SLO. Une alerte sur « plus de 1 % de réponses 5xx » se construit dans [Cloud Monitoring](#cloud-monitoring). À éviter aussi pour les erreurs côté client d'une application web ou mobile : les exceptions JavaScript du navigateur ne sont pas collectées d'office (seule une bibliothèque expérimentale, non officielle, les envoie à l'API), et pour Android et iOS Google recommande Firebase Crashlytics. Enfin, ce n'est pas un outil de gestion de tickets : un groupe porte un état et un lien vers un ticket externe, sans assignation ni commentaire.

## Alternatives en logiciel libre

- **GlitchTip** (MIT) : suivi d'erreurs compatible avec les SDK Sentry, regroupement des occurrences (type, message, emplacement ou empreinte fournie), états de résolution et notifications : l'équivalent libre le plus direct. Sentry lui-même est publié sous licence FSL, qui n'est pas une licence libre.
- **Errbit** (MIT) : collecteur d'erreurs compatible avec le protocole Airbrake, avec regroupement, notifications et suivi de résolution.
- **OpenTelemetry** (Apache 2.0) : les exceptions enregistrées comme événements de journal (leur enregistrement en événements de span est déprécié), exploitables dans le backend de son choix.
- **Loki** (AGPL v3) ou **OpenSearch** (Apache 2.0) avec des règles d'extraction : approche par les journaux, sans regroupement d'erreurs par trace de pile mais sans instrumentation supplémentaire.
- **Prometheus** (Apache 2.0) et **Alertmanager** (Apache 2.0) : compteurs d'exceptions exposés par l'application, pour la partie alerte sur volume d'erreurs.
