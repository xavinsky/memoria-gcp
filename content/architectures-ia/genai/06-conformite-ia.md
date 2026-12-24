---
title: Conformité d'une application générative
---

Où vont les données, combien de temps elles restent, et ce que la réglementation demande : cette page rassemble les réponses pour une application bâtie sur [Gemini Enterprise Agent Platform](#gemini-enterprise-agent-platform). Ce n'est pas un avis juridique. Les règles elles-mêmes sont résumées dans [MemorIA ▸ AI Act et RGPD](https://tekio.org/memoria/#aisec-ai-act-rgpd).

## Les décisions à prendre

| Question | Réponse sur Google Cloud | Détail |
|---|---|---|
| Où le traitement a-t-il lieu ? | Endpoint régional ou `eu` ; **jamais `global`** si la [résidence](https://docs.cloud.google.com/gemini-enterprise-agent-platform/resources/data-residency) compte, et le bloquer par `constraints/gcp.restrictEndpointUsage` | [Choisir un modèle](#choisir-un-modele) |
| Les données entraînent-elles le modèle ? | Non, sans autorisation | [Évaluer et sécuriser](#evaluer-et-securiser) |
| Que conserve Google ? | Prompts suspects jusqu'à 90 jours pour la surveillance des abus (requêtes et réponses jusqu'à 30 jours sur les [*Google Frontier Models*](#choisir-un-modele)) ; requêtes de l'ancrage Google Search trois jours, Maps trente jours | [Évaluer et sécuriser](#evaluer-et-securiser) |
| Qui chiffre, qui voit ? | [CMEK](#chiffrement), [VPC Service Controls](#vpc-service-controls), Access Transparency sur les principaux modèles GA ; rien de tout cela en préversion | [Choisir un modèle](#choisir-un-modele) |
| Données personnelles dans le prompt ? | Les masquer avant l'appel par [Sensitive Data Protection](#sensitive-data-protection) ou Model Armor | [Évaluer et sécuriser](#evaluer-et-securiser) |
| Données personnelles dans les journaux ? | La journalisation des requêtes et réponses est désactivée par défaut ; l'activer rompt la non-conservation | [Évaluer et sécuriser](#evaluer-et-securiser) |

> [!WARNING]
> La surveillance des abus n'est pas chiffrée par CMEK, et certains modèles ou fonctions ont leur propre [conservation pour la surveillance des abus](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/abuse-monitoring) : une exigence de **non-conservation stricte** se vérifie modèle par modèle ([documentation](https://docs.cloud.google.com/gemini-enterprise-agent-platform/resources/zero-data-retention)).

## Avant la mise en production

1. **Classer le système** au sens de l'AI Act (interdit, haut risque, transparence, autre) et noter la décision
2. **Informer** l'utilisateur qu'il parle à une IA
3. **Fixer l'emplacement** : endpoint, buckets, tables, index et journaux dans la même juridiction
4. **Fixer les durées** : jeux d'évaluation, journaux de requêtes, traces d'agents
5. **Restreindre** : rôles [IAM](#cloud-iam) minimaux, périmètre VPC Service Controls en mode simulation d'abord
6. **Analyse d'impact (RGPD)** si le traitement présente un risque élevé ; contrat de sous-traitance à jour

## Alternatives en logiciel libre

Les mêmes exigences se tiennent sur sa propre infrastructure ; la conformité reste à démontrer, avec ou sans service géré.

- **vLLM** (Apache 2.0) : servir un modèle ouvert chez soi, quand aucune donnée ne doit sortir.
- **Presidio** (MIT) : détecter et masquer les données personnelles, comme Sensitive Data Protection.
- **Open Policy Agent** (Apache 2.0) : écrire en règles les emplacements et les usages autorisés, et les contrôler avant déploiement, à côté des règles d'organisation.
- **MLflow** (Apache 2.0) : garder la trace des versions de modèle, des évaluations et des décisions, qui constituent le dossier technique.
