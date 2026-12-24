---
title: Antigravity
subgroup: Poste de développement
icon: categories/developer-tools
schema:
  size: [760, 300]
  zones:
    - {label: Poste du développeur, x: 10, y: 16, w: 400, h: 268}
    - {label: Projet GCP, x: 440, y: 16, w: 306, h: 268}
  nodes:
    agy: {label: Antigravity, sub: "App, CLI, IDE", icon: categories/developer-tools, focus: true, x: 230, y: 110, w: 154, h: 60}
    repo: {label: Dépôt Git local, sub: "code, tests", icon: categories/devops, x: 26, y: 50, w: 180}
    chrome: {label: Navigateur, sub: "intégré ou Chrome local", icon: categories/web-mobile, x: 26, y: 190, w: 196}
    cb: {label: Cloud Build, sub: "intégration continue", icon: categories/devops, x: 458, y: 50, w: 270}
    run: {label: Cloud Run, sub: "service déployé", icon: produits/cloud-run, x: 458, y: 130, w: 270}
    gep: {label: Agent Platform, sub: "modèles Gemini", icon: produits/vertex-ai, x: 458, y: 212, w: 270}
  flows:
    - {from: agy, to: gep, text: "Chaque tour d'agent part vers le modèle choisi : sur l'offre d'un compte Google personnel ou, en entreprise, sur la licence ou le projet Google Cloud déclaré à la connexion."}
    - {from: agy, to: repo, from_offset: -10, text: "L'agent lit et écrit les fichiers du projet, lance les tests, dans le bac à sable du terminal quand il est actif, et rend un plan, des différentiels et un récapitulatif sous forme d'artefacts."}
    - {from: agy, to: chrome, from_offset: 10, control: true, text: "Le sous-agent navigateur ouvre l'application dans le navigateur intégré d'Antigravity App, au profil isolé, ou dans le Chrome local avec son profil courant (CLI, IDE) ; il clique, lit la page et rapporte ses constats."}
    - {from: repo, to: cb, text: "Une fois les modifications validées et poussées, le déclencheur Cloud Build reconstruit et teste le dépôt : la chaîne d'intégration reste le juge, pas le poste."}
    - {from: cb, to: run, text: "Cloud Build publie l'image et déploie le service ; l'agent n'a aucun rôle dans cette étape."}
docs:
  Site produit: https://antigravity.google
  Documentation: https://antigravity.google/docs/overview/
  Antigravity CLI: https://antigravity.google/docs/overview/?tab=cli
  Installation de la CLI: https://antigravity.google/docs/install/?tab=cli
  Référence de la CLI: https://antigravity.google/docs/cli/reference/
  Prise en main: https://antigravity.google/docs/getting-started/
  Extensions d'IDE: https://antigravity.google/docs/ide/extensions/
  Artefacts: https://antigravity.google/docs/artifacts/
  Navigateur: https://antigravity.google/docs/browser/
  Permissions de l'agent: https://antigravity.google/docs/permissions/
  Bac à sable du terminal: https://antigravity.google/docs/sandbox/
  Modèles: https://antigravity.google/docs/models/
  Offres et quotas: https://antigravity.google/docs/plans/
  SDK: https://antigravity.google/docs/sdk/overview/
  Déploiement en entreprise: https://antigravity.google/docs/enterprise/
  Outils de développement IA (Gemini Enterprise): https://docs.cloud.google.com/gemini/enterprise/docs/ai-developer-tools-overview
  Réglages administrateur: https://docs.cloud.google.com/gemini/enterprise/docs/ai-developer-tools-settings
  Tarifs: https://antigravity.google/pricing/
  Notes de version: https://antigravity.google/docs/changelog/
---

## Ce que c'est

Plateforme de développement agentique de Google : plusieurs surfaces (applications de bureau et mobile, web, terminal, IDE, SDK) bâties sur le même moteur d'agent. La connexion est partagée entre les surfaces locales ; le SDK s'authentifie par application.

- **Antigravity App.** Application de bureau autonome pour macOS, Linux et Windows, indépendante de tout IDE : elle sert de poste de commandement pour lancer, suivre et orchestrer des agents. Les conversations sont groupées en **projets**, qui couvrent au besoin plusieurs dossiers et plusieurs *worktrees* Git, avec réglages et permissions propres à chacun. S'y ajoutent un terminal intégré, la revue des différentiels avec indexation, *commit* et *push*, des tâches planifiées et la dictée vocale.
- **Web et mobile.** `antigravity.google.com` et les applications Android et iOS lancent des agents distants, dans un environnement géré par Google, et *Remote Control* permet de suivre et d'approuver une session qui tourne sur le poste. Ces surfaces ne sont pas ouvertes aux comptes Gemini Enterprise, et l'application mobile n'est pas disponible dans l'Espace économique européen, au Royaume-Uni ni en Suisse.
- **Antigravity CLI.** Interface en mode texte dans le terminal ; le binaire `agy` s'installe par script, dans `~/.local/bin` sur macOS et Linux, dans le profil utilisateur sur Windows. Même moteur d'agent et même système de permissions que l'application, avec ses propres réglages. Connexion par le trousseau du système, copier-coller d'un code OAuth en session SSH, identifiants par défaut de l'application (`AGY_ADC_AUTH=true`) ou clé API Gemini quand aucun navigateur n'est disponible. Un mode sans interface (`agy -p`) sert les exécutions automatisées, et `agy --hub` ouvre une interface web locale.
- **Antigravity IDE et extensions d'IDE.** Antigravity IDE est un éditeur complet publié par Google : panneau d'agent, revue des artefacts dans l'éditeur, complétion *Tab* avec suggestions à l'échelle du fichier, saut au point d'édition suivant et proposition des imports manquants. Il est réservé aux comptes Google personnels. Pour rester dans son éditeur habituel, des extensions apportent l'agent dans VS Code, Visual Studio, les IDE JetBrains, Android Studio, Zed, Xcode et Eclipse.
- **Antigravity SDK.** Bibliothèque Python libre (Apache 2.0), en version alpha, pour construire ses propres agents sur le même *harness* : outils et *skills* déclarés, sous-agents, politiques de sécurité, points d'entrée de cycle de vie, sortie structurée, modèles Gemini ou locaux.
- **Ce que fait l'agent.** Exécution de commandes système, lecture et écriture de fichiers, recherche sur le web, navigation, délégation à des sous-agents qui travaillent en parallèle. Il s'étend par serveurs **MCP**, *skills* décrites dans un fichier `SKILL.md`, règles, greffons, sous-agents personnalisés et *hooks* JSON qui exécutent un script local autour des appels d'outil et de modèle, ou à l'arrêt de l'agent.
- **Artefacts.** L'agent rend son travail sous forme de livrables : plan d'implémentation en Markdown, différentiels de code, diagrammes, images, captures et enregistrements du navigateur, récapitulatif de fin de tâche. Ils se commentent pour réorienter l'agent. Un plan d'implémentation attend une approbation avant les modifications, y compris quand la politique de revue est réglée sur *Always Proceed*.
- **Navigateur piloté.** Un sous-agent navigateur ouvre les pages, agit dessus, capture des images et relève les erreurs de console et les requêtes en échec. Dans l'application de bureau, pour les comptes éligibles, il utilise un **navigateur intégré** dont le profil est séparé de Chrome. Dans la CLI et les IDE, il pilote par le serveur MCP Chrome DevTools le **Chrome local et son profil courant**, avec ses cookies et ses sessions ouvertes, et peut enregistrer une vidéo. Des règles *allow*, *ask* et *deny* encadrent les sites atteints, et un site sans règle demande une approbation, sauf en préréglage *Turbo*.
- **Permissions et bac à sable.** Chaque opération sensible s'écrit `action(cible)` (`read_file`, `write_file`, `command`…) et passe par trois listes évaluées dans l'ordre **Deny > Ask > Allow**. Trois préréglages pour les comptes personnels : *Request Review*, par défaut (commandes autorisées dans le bac à sable, demande au-delà), *Auto* (les commandes hors du bac à sable jugées sûres et réversibles passent sans demande) et *Turbo* (aucun bac à sable, système de fichiers entier). En Gemini Enterprise, l'administrateur fixe séparément l'accès aux fichiers, l'exécution des commandes et le bac à sable, désactivé par défaut. Le bac à sable du terminal repose sur les primitives du système (espaces de noms du noyau sous Linux, `sandbox-exec` sous macOS), sans machine virtuelle ni conteneur à gérer : il bloque `~/.ssh` et les fichiers `.env` et coupe le réseau hors des domaines autorisés. Sous Windows, les commandes s'exécutent dans un AppContainer (Windows 11 24H2 avec la mise à jour d'août 2026 au moins), et les chemins sont normalisés avant l'évaluation des règles.
- **Modèles.** Le modèle se choisit dans la conversation, où il reste en place d'un message à l'autre ; changé en cours d'exécution, il ne prend effet qu'au tour suivant. Gemini Helium et Gemini 4 Hydrogen sont ouverts à toutes les offres, Helium étant le défaut des comptes gratuits, Google AI Plus et des essais Pro. Gemini 4 Neon (défaut des nouvelles conversations là où il est inclus) et Carbon exigent Google AI Pro payant, Ultra ou une offre professionnelle, de même que l'*Orchestrator*, qui fait planifier un grand modèle et exécuter un modèle rapide. Gemini 4 Argon, Gemini 3.8, 3.7 et 3.6 Flash et 3.1 Pro [!PREVERSION] sont réservés à Gemini Enterprise et à la facturation à l'usage sur un projet Google Cloud. Claude Sonnet 5.5 et Opus 5.5 sont proposés sur Google AI Pro hors essai, Ultra et, en entreprise, sur activation par l'administrateur avec paiement à l'usage. La génération d'images passe par un modèle dédié, non paramétrable.
- **Offres et facturation.** Pour un compte personnel, l'accès est gratuit avec des quotas de base, et les offres Google AI Pro et Ultra élèvent les limites ; les dépassements se paient en **crédits IA** achetés d'avance, au tarif de consommation de Gemini Enterprise, si l'option de dépassement est activée. Une clé d'API Gemini personnelle peut aussi facturer les conversations locales à l'usage. Une organisation a le choix entre les offres *Gemini Team* (par siège, 200 sièges au plus), le paiement à l'usage Google Workspace par crédits prépayés, l'API [Gemini Enterprise Agent Platform](#gemini-enterprise-agent-platform) facturée à la consommation sur un projet Google Cloud, ou une licence **Gemini Enterprise** (Standard, Plus ou paiement à l'usage). Par la console Google Cloud, cette dernière voie demande un compte de facturation éligible (sur facture, ou libre-service avec crédits prépayés) et les API `discoveryengine.googleapis.com` et `businessaicode.googleapis.com`, plus `aiplatform.googleapis.com` pour les dépassements et les modèles tiers.
- **En entreprise.** Avec Gemini Enterprise par la console Google Cloud : connexion unique avec le compte professionnel ou fédération d'identité de personnel (*Workforce Identity Federation*, avec Okta par exemple), licence propre à un projet et à un emplacement. Trois emplacements (`global`, `us`, `eu`) ; les modèles en préversion et la génération d'images ne sont servis que par `global`. La journalisation des requêtes, des réponses et des métadonnées dans le projet est **désactivée par défaut**. VPC Service Controls couvre les API Business AI Code, Discovery Engine et Agent Platform. Le rôle `roles/discoveryengine.agentspaceUser` est requis pour accéder aux outils, y compris pour un administrateur.
- **Limites d'usage.** Les quotas individuels ne se comptent pas en nombre de prompts mais en quantité de travail fourni par l'agent : une tâche courte en consomme peu, une tâche longue beaucoup. Les offres Pro et Ultra rechargent leur quota toutes les cinq heures dans la limite d'un plafond hebdomadaire ; les comptes gratuits et Plus sont rechargés à la semaine. Les complétions *Tab* sont illimitées. La documentation annonce que ces limites peuvent être ajustées selon la capacité disponible.
- **Place parmi les outils Google.** Les offres individuelles (compte Google personnel, Google AI Pro, Google AI Ultra) passent par Antigravity. Les extensions [Gemini Code Assist](#gemini-code-assist) et Gemini CLI servent les abonnements Standard et Enterprise existants (plus de nouvel achat depuis le 9 octobre 2026), qui gardent la personnalisation sur dépôts privés, les citations de sources et l'assistance hors de l'IDE. [Cloud Code](#cloud-code) reste l'extension du cycle conteneur (manifestes Kubernetes, émulateur Cloud Run, skaffold, débogage local) ; son assistance par modèle relève de l'extension distincte Gemini Code Assist. Le produit est documenté sur `antigravity.google`, et son usage avec Gemini Enterprise également dans la documentation Google Cloud.

> [!WARNING]
> Le préréglage **Turbo** supprime le bac à sable et les demandes d'autorisation sur les commandes et les fichiers : seules les règles *Deny* et quelques garde-fous arrêtent encore l'agent. À réserver à un dépôt dont on contrôle le contenu, et à régler par projet plutôt que globalement. Les agents distants (web et mobile) l'appliquent par défaut.

## À quoi ça sert

- Confier une tâche à plusieurs étapes sur un dépôt (implémenter une fonctionnalité, migrer un appel d'API, écrire une série de tests) en gardant la main aux jalons grâce au plan d'implémentation et aux différentiels commentables.
- Travailler sur plusieurs chantiers en parallèle : un projet par dépôt ou par *worktree*, des sous-agents qui traitent en arrière-plan les parties indépendantes d'un même problème.
- Itérer sur une interface avec vérification réelle : l'agent recharge la page, clique et capture l'écran, au lieu d'affirmer que le correctif fonctionne.
- Travailler depuis le terminal, une session SSH ou une machine sans interface graphique avec `agy`, en réutilisant les réglages et permissions du poste.
- Automatiser des vérifications récurrentes par tâches planifiées, ou intégrer l'agent à une chaîne existante par le mode sans interface et les *hooks* JSON.
- Encadrer l'usage à l'échelle d'une organisation : licence Gemini Enterprise, résidence des données en `us` ou `eu`, VPC Service Controls, journalisation dans le projet, rôles IAM.

**À éviter** quand l'organisation a déjà des licences Gemini Code Assist Standard ou Enterprise et compte sur leurs apports : suggestions alignées sur les dépôts privés, citations de sources, indemnisation contractuelle, assistance dans BigQuery, Cloud Run ou la console. Dans ce cas, rester sur [Gemini Code Assist](#gemini-code-assist) dans son IDE. À éviter aussi pour le cycle conteneur (écrire des manifestes, déboguer un service sur minikube ou sur l'émulateur Cloud Run), qui relève de [Cloud Code](#cloud-code), et pour déployer : un agent sur un poste ne remplace pas [Cloud Build](#cloud-build) et une chaîne d'intégration tracée. Enfin, ce n'est pas un poste de travail infogéré : pour imposer une image, des dépendances et un périmètre réseau identiques à toute l'équipe, c'est [Cloud Workstations](#cloud-workstations) qu'il faut, quitte à y installer la CLI. Restrictions à vérifier avant de s'engager : en Gemini Enterprise, ni Antigravity IDE, ni le web, ni le mobile, et pas de certification ISO 27001, SOC ou FedRAMP ; l'accès est limité à une liste de pays et aux utilisateurs majeurs.

> [!TIP]
> Utiliser les identifiants Antigravity dans un logiciel tiers, hors du moteur officiel, est interdit par les conditions d'utilisation et expose à la suspension de l'accès. Pour piloter Gemini depuis un autre outil, les voies prévues sont une clé d'API Gemini, l'API Agent Platform ou, dans les applications participantes, la connexion avec un abonnement Google AI Ultra. Appeler `agy -p` depuis un autre outil reste permis.

## Alternatives en logiciel libre

- **OpenHands** (MIT) : l'équivalent le plus complet : des agents qui lisent et écrivent le dépôt, exécutent des commandes, au choix dans un bac à sable Docker, et pilotent un navigateur, avec un modèle au choix.
- **Aider** (Apache 2.0) : assistant en ligne de commande qui édite le dépôt et valide dans Git, proche de l'esprit de la CLI.
- **OpenCode** (MIT) : agent de codage en interface texte dans le terminal, l'équivalent direct d'`agy` pour les postes sans interface graphique et les sessions SSH.
- **Cline** (Apache 2.0) : agent en extension VS Code, avec séparation du plan et de l'exécution, autorisation par outil et serveurs MCP.
- **Goose** (Apache 2.0) : agent de bureau et en ligne de commande, extensible par MCP, pour les tâches qui dépassent l'édition de code.
- **Chrome DevTools MCP** (BSD 3 clauses, publié par l'équipe Chrome) et **Playwright MCP** (Apache 2.0) : la brique « navigateur piloté » seule, branchable sur n'importe quel agent qui parle MCP.
- **Ollama**, **llama.cpp** et **vLLM** : service local ou interne des modèles ouverts que ces clients appellent, pour une chaîne complète sans envoi de code à l'extérieur.
