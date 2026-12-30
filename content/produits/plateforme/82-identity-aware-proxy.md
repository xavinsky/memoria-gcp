---
title: Identity-Aware Proxy
subgroup: IAM et sécurité
icon: categories/security-identity
schema:
  size: [760, 320]
  zones:
    - {label: Projet GCP, x: 200, y: 16, w: 548, h: 290}
  nodes:
    users: {label: Utilisateurs, sub: "navigateur, SSH", external: true, x: 8, y: 120, w: 170}
    lb: {label: Cloud Load Balancing, sub: "proxy HTTPS", icon: categories/networking, x: 218, y: 46, w: 216}
    iap: {label: Identity-Aware Proxy, sub: "authentifie, autorise", icon: categories/security-identity, focus: true, x: 218, y: 140, w: 216, h: 64}
    iam: {label: IAM, sub: "IAP-secured Web App User", icon: categories/security-identity, x: 218, y: 244, w: 216}
    run: {label: Cloud Run, sub: "service protégé", icon: produits/cloud-run, x: 480, y: 46, w: 200}
    vm: {label: Compute Engine, sub: "SSH par tunnel IAP", icon: produits/compute-engine, x: 480, y: 244, w: 250}
  flows:
    - {from: users, to: lb, from_offset: -12, text: "La requête HTTPS arrive sur le load balancer externe, dont le service de backend a IAP activé."}
    - {from: lb, to: iap, text: "Avant d'atteindre le backend, la requête part vers le serveur d'authentification d'IAP, qui redirige le navigateur vers la connexion Google si aucun cookie valide n'est présent."}
    - {from: iam, to: iap, control: true, text: "IAP vérifie ensuite que l'identité obtenue porte le rôle IAP-secured Web App User ; un niveau d'accès peut y ajouter des conditions d'appareil, d'adresse IP ou de pays."}
    - {from: iap, to: run, from_offset: -14, text: "La requête autorisée repart vers le service, enrichie d'un en-tête signé qui porte l'adresse e-mail et l'identifiant de l'utilisateur."}
    - {from: users, to: iap, from_offset: 12, text: "Pour une session d'administration, gcloud ouvre un tunnel vers IAP plutôt qu'une connexion directe."}
    - {from: iap, to: vm, from_offset: 14, text: "Le transfert TCP relaie alors le flux vers le port 22 d'une VM dépourvue d'adresse IP externe, sans ouvrir ce port sur internet."}
docs:
  Documentation: https://docs.cloud.google.com/iap/docs
  Concepts: https://docs.cloud.google.com/iap/docs/concepts-overview
  Gérer les accès: https://docs.cloud.google.com/iap/docs/managing-access
  Transfert TCP: https://docs.cloud.google.com/iap/docs/tcp-forwarding-overview
  Utiliser le transfert TCP: https://docs.cloud.google.com/iap/docs/using-tcp-forwarding
  En-têtes signés: https://docs.cloud.google.com/iap/docs/signed-headers-howto
  Identités externes: https://docs.cloud.google.com/iap/docs/external-identities
  Activer sur Cloud Run: https://docs.cloud.google.com/iap/docs/enabling-cloud-run
  Personnaliser la page de connexion: https://docs.cloud.google.com/iap/docs/customizing
  Access Context Manager: https://docs.cloud.google.com/access-context-manager/docs/overview
  API REST: https://docs.cloud.google.com/iap/docs/reference/rest
  Commandes gcloud: https://docs.cloud.google.com/sdk/gcloud/reference/iap
  Tarifs: https://cloud.google.com/iap/pricing
  Notes de version: https://docs.cloud.google.com/iap/docs/release-notes
---

## Ce que c'est

Une couche d'autorisation centrale placée devant des applications servies en HTTPS, et devant les ports d'administration des machines. Plutôt que d'ouvrir un VPN ou de filtrer par adresse IP, on décide qui a le droit d'entrer à partir d'une identité et du rôle IAM qu'elle porte.

- **Où il s'insère.** Sur un service de backend de [Cloud Load Balancing](#cloud-load-balancing), sur un service [Cloud Run](#cloud-run) directement, ou sur une application [App Engine](#app-engine). L'infrastructure de service vérifie que IAP est activé et adresse la requête au serveur d'authentification avant de laisser passer quoi que ce soit.
- **Authentification.** Trois sources d'identité : les **comptes Google** du domaine, les identités d'un fournisseur externe via la **fédération d'identité de personnel**, et les utilisateurs finaux d'une application via [Identity Platform](#identity-platform) — e-mail et mot de passe, ou connexion sociale. Une fois authentifié, le navigateur conserve un jeton dans un cookie.
- **Autorisation.** Le rôle **IAP-secured Web App User** (`roles/iap.httpsResourceAccessor`) accordé sur la ressource ou sur le projet suffit à ouvrir l'accès. Les conditions IAM et les **niveaux d'accès** d'Access Context Manager (adresse IP, région, état de l'appareil géré) s'y ajoutent : c'est l'accès contextuel. Les identités d'Identity Platform échappent à IAM : c'est à l'application de filtrer l'accès, d'après les attributs que porte le JWT transmis par IAP.
- **En-têtes signés.** IAP transmet au backend un JWT signé par Google (`X-Goog-IAP-JWT-Assertion`) qui contient l'adresse e-mail et l'identifiant stable de l'utilisateur. L'application doit **vérifier cette signature** : c'est ce qui la protège d'une requête qui contournerait le proxy.
- **Transfert TCP.** Un tunnel chiffré vers un port arbitraire d'une VM, sans adresse IP externe ni bastion (les cibles placées derrière un load balancer ne sont pas prises en charge) : `gcloud compute ssh --tunnel-through-iap` pour SSH, un relais local pour RDP ou pour l'interface d'administration d'une base. Des **groupes de destinations** étendent le tunnel à des adresses IP ou des noms d'hôtes privés, réseaux reliés par VPN ou Interconnect compris. Le rôle correspondant est **IAP-secured Tunnel User**.
- **Client OAuth.** Par défaut, IAP authentifie avec un client OAuth géré par Google, sans identifiant à créer dans le projet, et qui n'admet que les utilisateurs de l'organisation. Un client OAuth personnalisé est nécessaire pour les utilisateurs extérieurs, pour sa propre marque sur l'écran de consentement ou pour certains accès programmatiques ; supprimer ses identifiants casse le service. La page de refus se personnalise aussi.
- **Limites de responsabilité.** Sur [Compute Engine](#compute-engine) et [GKE](#gke), qui atteint le port applicatif de la VM contourne IAP. Les règles de pare-feu doivent n'y laisser entrer que le load balancer et ses contrôles d'état ; elles ne peuvent rien contre du code qui tourne sur la même VM. Sur Cloud Run, activer IAP sur le service protège toutes les entrées, y compris l'URL `run.app` ; l'activer sur le load balancer seulement laisse cette URL ouverte — et il ne faut jamais l'activer aux deux endroits à la fois.
- **Facturation.** Protéger des applications et des ressources hébergées sur Google Cloud ne coûte rien pour le proxy lui-même ; le load balancer, les VM et les services restent facturés. Sont payants, avec **Chrome Enterprise Premium** : le proxy vers des ressources hors Google Cloud, la personnalisation d'IAP, les attributs d'appareil dans les niveaux d'accès et les niveaux d'accès personnalisés.

> [!WARNING]
> Un service Cloud Run derrière un load balancer reste joignable par son URL `run.app` tant qu'on n'a pas désactivé celle-ci ou restreint l'entrée au trafic interne et aux load balancers. Activer IAP sur le load balancer sans fermer cette URL laisse une entrée qu'IAP ne protège pas.

## À quoi ça sert

- Publier une application interne — outil d'administration, tableau de bord, préproduction — sur internet, avec un contrôle d'accès par groupe plutôt qu'un VPN pour tout le monde.
- Ouvrir une application à des prestataires ou à des clients dont on ne veut pas gérer les comptes Google, en s'appuyant sur Identity Platform pour leurs identités.
- Remplacer un bastion SSH : les VM n'ont plus d'adresse IP externe, le port 22 n'est ouvert qu'aux plages du proxy, et chaque connexion est soumise à un rôle IAM, et tracée dans Cloud Audit Logs dès que les journaux d'accès aux données d'IAP sont activés (ils ne le sont pas par défaut).
- Appliquer une politique contextuelle uniforme : accès refusé hors d'un pays, ou hors d'un appareil géré par l'entreprise (licence Chrome Enterprise Premium pour ce dernier critère), sans modifier les applications.
- Déléguer l'authentification d'une application héritée qui n'en a pas : le backend n'a plus qu'à lire l'en-tête signé pour connaître l'utilisateur.

**À éviter** pour un appel de service à service : entre deux services Cloud Run, un jeton d'identité et le rôle `roles/run.invoker` suffisent, sans passer par une interface de connexion. À éviter aussi pour un protocole qui n'est ni HTTPS ni un flux TCP relayé — pour ouvrir un réseau entier à des postes distants, c'est [Cloud VPN](#cloud-vpn). Et pour filtrer le trafic sur son contenu plutôt que sur l'identité — injections, robots, volumétrie — c'est le rôle de [Cloud Armor](#cloud-armor), évalué avant IAP sur un load balancer d'application externe global (après lui sur le classique, hors stratégies de périphérie).

## Alternatives en logiciel libre

- **oauth2-proxy** : proxy inverse qui délègue l'authentification à un fournisseur OIDC ou OAuth puis transmet l'identité au backend par en-tête — l'équivalent le plus direct, souvent placé devant un Ingress.
- **Pomerium** : passerelle d'accès identifiée avec politique par route et prise en compte du contexte (appareil, réseau), très proche du modèle d'IAP.
- **Authelia** : portail d'authentification et d'autorisation pour proxy inverse, avec second facteur et règles par domaine et par chemin.
- **Teleport** : accès identifié à SSH, Kubernetes, bases de données et applications web, avec certificats courts et enregistrement des sessions — le pendant du transfert TCP, en plus complet.
- **Keycloak** avec **mod_auth_openidc** : la même mécanique construite à partir d'un serveur d'identité et d'Apache HTTP Server en proxy inverse.
