# devsecops-demo

![CI](https://github.com/mhdicodes/devsecops-demo/actions/workflows/ci.yml/badge.svg)

Chaîne CI/CD sécurisée (DevSecOps) pour une petite application Flask de démonstration.
Chaque modification passe par des contrôles de sécurité automatiques. Si un contrôle échoue, le code ne peut pas entrer dans `main`.

## Application

API Flask avec base SQLite :

| Route | Rôle |
|---|---|
| `GET /` | Vérifie que l'application fonctionne |
| `GET /notes` | Liste les notes |
| `POST /notes` | Ajoute une note (`{"text": "..."}`) |
| `GET /search?q=...` | Cherche dans les notes |

## Architecture de la chaîne

```mermaid
flowchart LR
    A[Commit / Pull request] --> B[test]
    A --> C[secrets-scan]
    A --> D[sast]
    A --> E[sca]
    A --> F[container-scan + SBOM]
    A --> G[iac-scan]
    A --> H[dast]
    B & C & D & E & F & G & H --> I{Quality gate}
    I -- KO --> J[Fusion bloquée]
    I -- OK --> K[Merge dans main]
    K --> L[Build + push image + signature Cosign]
```

Les 7 contrôles tournent en même temps. Durée totale d'environ 1 min 30 s.

## Les contrôles

| Job | Outil | Ce qu'il cherche |
|---|---|---|
| `test` | pytest | Les tests de l'application |
| `secrets-scan` | Gitleaks | Mots de passe et clés dans le code et l'historique |
| `sast` | Bandit | Code risqué (injection SQL, écoute sur toutes les interfaces) |
| `sca` | pip-audit | Bibliothèques avec des CVE connues |
| `container-scan` | Trivy | Failles HIGH et CRITICAL de l'image, et création du SBOM (CycloneDX) |
| `iac-scan` | Checkov | Mauvaise configuration du Dockerfile et des workflows |
| `dast` | OWASP ZAP | Attaque l'application en marche (mode audit) |
| `publish-sign` | Cosign | Publie et signe l'image, seulement depuis `main` |

## Protection de la chaîne

- Branche `main` protégée par un ruleset : pull request obligatoire et 7 contrôles verts.
- Droits minimaux du jeton GitHub (`contents: read`), écriture seulement pour la publication.
- Signature sans clé (OIDC GitHub) : aucun secret à stocker.
- Dependabot met à jour chaque semaine les bibliothèques, l'image Docker et les actions.
- Politique complète : voir [SECURITY_POLICY.md](SECURITY_POLICY.md).

## Guide pour les développeurs

1. Ne travaillez jamais directement sur `main` : créez une branche et ouvrez une pull request.
2. Attendez les 7 contrôles. Un contrôle rouge bloque la fusion.
3. Cliquez sur le job rouge pour lire l'erreur, corrigez, puis poussez de nouveau.
4. Ne mettez jamais de secret dans le dépôt, même pour un test.
5. Pour une exception, suivez la procédure de [SECURITY_POLICY.md](SECURITY_POLICY.md) (raison, responsable, date d'expiration).

### Lancer en local

```bash
pip install -r requirements.txt
python -m pytest
python app.py            # écoute sur 127.0.0.1:5000
```

Avec Docker :

```bash
docker build -t devsecops-demo .
docker run -p 5000:5000 devsecops-demo
```

## Résultats (avant / après DevSecOps)

| Mesure | Avant (CI seule) | Après (DevSecOps) |
|---|---|---|
| Contrôles dans la chaîne | 1 (tests) | 7 + signature |
| Durée de la chaîne | 13 s | 1 min 29 s |
| Problèmes de code (SAST) | non vérifié | 2 trouvés, 2 corrigés |
| CVE des bibliothèques (SCA) | non vérifié | 4 trouvées (2 bibliothèques), corrigées |
| Image (HIGH/CRITICAL corrigeables) | non vérifié | 0 |
| Dockerfile (IaC) | non vérifié | 1 trouvé, corrigé |
| DAST (ZAP) | non vérifié | 0 High, 1 Medium, 4 Low, 1 Info |
| Merge d'un code vulnérable | possible | bloqué |

## Démonstration

Commit vulnérable (injection SQL) puis `sast` rouge et fusion bloquée, puis correction avec une requête paramétrée, puis tout vert et fusion autorisée.
