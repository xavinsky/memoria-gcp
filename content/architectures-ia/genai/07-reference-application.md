---
title: "Architecture de référence : application générative"
schema:
  size: [760, 320]
  zones:
    - {label: Projet GCP, x: 170, y: 16, w: 576, h: 288}
  nodes:
    user: {label: Utilisateur, x: 16, y: 124, w: 110, external: true}
    run: {label: Cloud Run, sub: "application", icon: produits/cloud-run, focus: true, x: 200, y: 122, w: 170}
    armor: {label: Model Armor, sub: "filtres", icon: categories/security-identity, x: 200, y: 36, w: 170}
    gemini: {label: Gemini platform, sub: "Gemini, endpoint eu", icon: produits/vertex-ai, x: 520, y: 122, w: 200}
    index: {label: Index, sub: "passages et vecteurs", icon: categories/databases, x: 190, y: 230, w: 190}
    gcs: {label: Cloud Storage, sub: "documents", icon: produits/cloud-storage, x: 520, y: 230, w: 200}
    logs: {label: Observabilité, sub: "traces, journaux", icon: categories/observability, x: 520, y: 36, w: 200}
  flows:
    - {from: user, to: run, text: "L'utilisateur authentifié pose sa question à l'application"}
    - {from: run, to: armor, text: "La question est inspectée avant d'atteindre le modèle, la réponse avant d'être affichée"}
    - {from: run, to: index, text: "Recherche des passages que cet utilisateur a le droit de lire"}
    - {from: run, to: gemini, text: "Appel du modèle avec les consignes, les passages et la question"}
    - {from: run, to: logs, text: "Traces et mesures, sans données personnelles en clair"}
    - {from: gcs, to: index, text: "Découpage, embeddings et indexation des documents à chaque changement"}
---

Un cas courant, de bout en bout : un assistant interne qui répond à partir des documents de l'entreprise, avec sources et droits d'accès. Chaque choix renvoie à la page qui le détaille.

## Les choix

| Brique | Choix par défaut | Quand en changer | Détail |
|---|---|---|---|
| Modèle | Gemini 3.8 Flash, endpoint `eu` | Flash-Lite si l'évaluation montre qu'il suffit | [Choisir un modèle](#choisir-un-modele) |
| Récupération | Vecteurs et mots-clés, reclassement | Agent search pour un service clé en main | [RAG](#rag) |
| Application | [Cloud Run](#cloud-run), identité de service dédiée | [GKE](#gke) si la plateforme y vit déjà | [Choisir le calcul](#choisir-le-calcul) |
| Accès | [Identity-Aware Proxy](#identity-aware-proxy) ; filtre des droits **dans la requête** à l'index | [Identity Platform](#identity-platform) pour des clients externes | [Authentifier un appel](#authentifier-un-appel) |
| Garde | [Model Armor](#evaluer-et-securiser), masquage des données personnelles | selon le risque du cas | [Évaluer et sécuriser](#evaluer-et-securiser) |
| Qualité | Jeu d'évaluation rejoué à chaque changement, juge sur un échantillon du trafic | | [Évaluer et sécuriser](#evaluer-et-securiser) |
| Conformité | Résidence `eu`, durées de conservation fixées | | [Conformité](#conformite-ia) |

## Ordre de construction

1. Écrire le **jeu d'évaluation** : questions, passages attendus, réponses attendues, questions sans réponse
2. Indexer les documents et mesurer la **récupération** seule
3. Brancher le modèle, mesurer fidélité et pertinence
4. Ajouter droits d'accès, garde, traces ; tester les attaques
5. Déployer en [CI/CD](#cicd-data-ia), ouvrir à un petit groupe, suivre coût et qualité

## Chiffrer le cas

> Ordres de grandeur pour un trafic donné, variables selon la région, le modèle et la date ; calculer avec le [calculateur de prix Google Cloud](https://cloud.google.com/products/calculator).

Hypothèses : 100 000 questions par mois ; 6 000 jetons en entrée (consignes, cinq passages, historique) et 500 en sortie par question, sur l'endpoint `eu`. Les montants de 3.8 Flash sont au tarif standard, applicable à partir du 1er janvier 2027 (1,65 $ et 8,25 $ par million de jetons) ; un tarif de lancement, qui les divise par deux, expire le 31 décembre 2026.

| Poste | Calcul | Par mois |
|---|---|---|
| Gemini 3.8 Flash, entrée | 600 millions de jetons en entrée | de l'ordre de 1 000 $ |
| Gemini 3.8 Flash, sortie | 50 millions de jetons en sortie | de l'ordre de 400 $ |
| Juge sur 5 % du trafic | 5 000 évaluations de 7 000 jetons en entrée et 300 en sortie, en 3.5 Flash | de l'ordre de 70 $ |
| Embeddings des questions | 3 millions de jetons (`gemini-embedding-2`) | négligeable, moins de 1 $ |
| Cloud Run | 500 000 s d'1 vCPU et 1 Gio (5 s par question, sans partage d'instance), facturés à la vCPU-seconde et à la Gio-seconde | de l'ordre de 10 $ |

Le même trafic en **3.5 Flash-Lite** coûte de l'ordre de 200 $ en entrée et de 140 $ en sortie, soit environ quatre fois moins que les 1 400 $ par mois de 3.8 Flash. L'indexation initiale de 10 000 passages de 800 jetons coûte de l'ordre de quelques dollars.

Ne sont **pas** comptés : l'index (son coût dépend du service choisi et se paie souvent à l'heure), Model Armor, les journaux, le réseau et les documents stockés. Les jetons du modèle dominent ici : les premiers leviers sont la longueur du prompt (nombre de passages), le choix du modèle et le [cache de contexte](#appeler-gemini).

> [!WARNING]
> Un tarif change et un trafic se devine mal : refaire le calcul avec le [simulateur de Google](https://cloud.google.com/products/calculator), puis poser un [budget avec alertes](#facturation-et-budgets) avant d'ouvrir l'accès.

## Pièges

- **Filtrer les droits après la génération.** Le modèle a déjà lu le document interdit : le filtre va dans la requête à l'index.
- **Évaluer à l'œil.** Sans jeu rejoué, un changement de modèle ou de découpage dégrade en silence.
- **Chiffrer les seuls jetons.** Un index ou un endpoint payé à l'heure coûte aussi quand personne ne l'utilise.

## Alternatives en logiciel libre

La même architecture tient sur sa propre infrastructure.

- **vLLM** (Apache 2.0) : servir un modèle ouvert avec une API compatible OpenAI.
- **Qdrant** (Apache 2.0) : index vectoriel et recherche hybride, avec filtres de droits dans la requête.
- **Presidio** (MIT) : masquer les données personnelles.
- **MLflow** (Apache 2.0) : traces, jeux d'évaluation et scorers.
- **LangGraph** (MIT) : orchestrer les étapes quand l'application devient un agent.
