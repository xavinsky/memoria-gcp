---
title: Text-to-Speech
subgroup: APIs ML
icon: categories/ai-machine-learning
schema:
  size: [760, 300]
  zones:
    - {label: Projet GCP, x: 170, y: 16, w: 470, h: 268}
  nodes:
    cms: {label: Rédaction, sub: "articles, scripts", external: true, x: 8, y: 128, w: 146}
    run: {label: Cloud Run, sub: "service de synthèse", icon: produits/cloud-run, x: 196, y: 128, w: 196}
    tts: {label: Text-to-Speech, sub: "Chirp 3 HD, SSML", icon: categories/ai-machine-learning, focus: true, x: 440, y: 36, w: 190, h: 66}
    fs: {label: Firestore, sub: "état des synthèses", icon: categories/databases, x: 196, y: 216, w: 196}
    gcs: {label: Cloud Storage, sub: "MP3, LINEAR16", icon: produits/cloud-storage, x: 440, y: 216, w: 190}
    app: {label: Auditeurs, sub: "lecteur web", external: true, x: 660, y: 216, w: 96}
  flows:
    - {from: cms, to: run, text: "Le texte à vocaliser est envoyé au service, en clair ou en SSML"}
    - {from: run, to: tts, offset: -14, text: "synthesize renvoie l'audio encodé en base64 pour un texte de 5 000 octets au plus"}
    - {from: run, to: tts, offset: 14, text: "Un texte plus long est découpé sur les phrases en blocs de 5 000 octets au plus, synthétisés un à un"}
    - {from: run, to: gcs, text: "Le service assemble les morceaux et écrit le fichier audio dans le bucket"}
    - {from: run, to: fs, text: "Le service suit l'état de chaque synthèse et l'adresse du fichier produit"}
    - {from: gcs, to: app, text: "Le fichier est servi aux auditeurs par une URL signée"}
docs:
  Page produit: https://cloud.google.com/text-to-speech
  Documentation: https://docs.cloud.google.com/text-to-speech/docs
  API REST: https://docs.cloud.google.com/text-to-speech/docs/reference/rest
  Bibliothèques clientes: https://docs.cloud.google.com/text-to-speech/docs/libraries
  Client Python: https://docs.cloud.google.com/python/docs/reference/texttospeech/latest
  Voix et langues: https://docs.cloud.google.com/text-to-speech/docs/list-voices-and-types
  Référence SSML: https://docs.cloud.google.com/text-to-speech/docs/ssml
  Modèles Gemini-TTS: https://docs.cloud.google.com/text-to-speech/docs/gemini-tts
  Quotas et limites: https://docs.cloud.google.com/text-to-speech/quotas
  Tarifs: https://cloud.google.com/text-to-speech/pricing
  Notes de version: https://docs.cloud.google.com/text-to-speech/docs/release-notes
---

## Ce que c'est

API de **synthèse vocale** : on envoie du texte et le choix d'une voix, le service renvoie un fichier audio. Aucun modèle à héberger, appel en REST ou par bibliothèque cliente.

- **Familles de voix.** *Chirp 3: HD* pour le conversationnel, avec contrôles audio avancés et diffusion du texte en flux ; *Studio* pour la narration ; *Neural2*, *WaveNet* et *Standard*, plus anciennes et moins chères. Les modèles *Gemini-TTS* se pilotent par une consigne en langage naturel plutôt que par des balises ; les générations 2.5 et 3.1 [!PREVERSION] s'appellent par cette API mais ont un retrait daté (28 janvier 2027 pour 2.5 Flash-Lite, 28 février 2027 pour 3.1 Flash, 15 juin 2027 pour 2.5 Flash et Pro). Pour un nouveau projet, les modèles Gemini 3.8 TTS s'appellent seulement par Gemini platform.
- **Entrée** : texte brut ou **SSML** (pauses, prononciation, emphase, épellation). Chirp 3: HD accepte un sous-ensemble de SSML en appel synchrone, pas en flux. Gemini-TTS ne se pilote pas en SSML : par cette API, style, accent et débit passent par la consigne, le texte et la consigne étant limités à 4 000 octets chacun, avec la possibilité de faire dialoguer plusieurs voix.
- **Deux modes.** *Synchrone* (`text:synthesize`), limité à **5 000 octets** par requête, réponse audio en base64. *Flux bidirectionnel*, pour vocaliser au fil de l'eau la sortie d'un modèle de langue. La synthèse de textes longs (`synthesizeLongAudio`) s'arrête le 28 janvier 2027 : découper le texte côté client.
- **Sorties** : LINEAR16, MP3, OGG Opus, MULAW et ALAW, avec choix du taux d'échantillonnage, de la vitesse, de la hauteur et du gain.
- **Voix personnalisées** : la réplication de voix de Gemini 3.8 TTS [!PREVERSION]. Le clonage instantané de Chirp 3 (*Instant Custom Voice*) n'accepte plus de nouvelles demandes d'accès.
- **Facturation au caractère envoyé**, espaces et balises SSML compris (sauf `<mark>`), par palier mensuel, avec un tarif qui dépend de la famille de voix (Chirp 3: HD, Studio, Neural2, Standard, WaveNet). Les modèles Gemini-TTS sont facturés en jetons d'entrée et de sortie. Le [calculateur de prix Google Cloud](https://cloud.google.com/products/calculator) permet de comparer les familles pour un volume donné.

> [!WARNING]
> La limite de 5 000 **octets** n'est pas une limite de 5 000 caractères : un texte accentué, et plus encore un texte en japonais ou en arabe, atteint le plafond bien avant. Découper sur les phrases.

## À quoi ça sert

- Donner une version audio d'un contenu écrit : articles, documentation, notifications.
- Serveurs vocaux et centres de contacts : messages d'accueil, réponses dynamiques, voix d'un agent conversationnel.
- Doublage d'une vidéo, en chaînant [Speech-to-Text](#speech-to-text), [Translation AI](#translation-ai) puis la synthèse.
- Accessibilité : lecture à voix haute dans une application web ou mobile.

**À éviter** quand la voix doit porter un jeu d'acteur précis, des émotions dirigées ou un dialogue à plusieurs personnages : les modèles Gemini TTS se pilotent par consigne et couvrent ces cas, avec Gemini 3.8 TTS par Gemini platform (dialogue à deux voix). À l'inverse, l'API reste préférable pour du volume à coût prévisible, pour une voix rigoureusement stable d'un appel à l'autre, pour un contrôle fin de la prononciation en SSML, et pour la latence d'un serveur vocal.

## Alternatives en logiciel libre

- **Piper** (licence GPL v3) : synthèse neuronale rapide sur processeur, nombreuses voix ; le choix courant pour l'embarqué et l'auto-hébergement.
- [!SOMMEIL] **Coqui TTS** (MPL 2.0) : boîte à outils complète, entraînement et clonage de voix ; vérifier la licence de chaque modèle préentraîné, certaines sont restreintes.
- **eSpeak NG** (GPL) : synthèse par formants, minuscule et très rapide, sans réalisme.
- [!SOMMEIL] **Kokoro** (Apache 2.0) : modèle compact de 82 millions de paramètres, à la qualité comparable à celle de modèles bien plus gros.
- **Festival** : moteur historique, encore utilisé pour son contrôle phonétique fin.
- [!SOMMEIL] **MaryTTS** : moteur historique en Java, au contrôle phonétique fin.
