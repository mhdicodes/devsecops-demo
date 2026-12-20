# Politique de sécurité du pipeline

Projet : chaîne CI/CD sécurisée (DevSecOps) pour `devsecops-demo`.

## 1. Seuils bloquants (quality gate)

Une pull request ne peut pas être fusionnée dans `main` si un des 7 contrôles est rouge.

| Contrôle | Outil | Ce qui bloque | Mode |
|---|---|---|---|
| Secrets | Gitleaks | Tout secret détecté | Bloquant |
| SAST (code) | Bandit | Gravité moyenne ou haute | Bloquant |
| SCA (bibliothèques) | pip-audit | Toute CVE connue | Bloquant |
| Image conteneur | Trivy | Gravité HIGH ou CRITICAL, avec correctif disponible | Bloquant |
| IaC (Dockerfile, workflows) | Checkov | Toute règle échouée | Bloquant |
| DAST | OWASP ZAP | Alertes High (prévu) | Audit pour l'instant |
| Tests | pytest | Tout test échoué | Bloquant |

Le DAST reste en mode audit (alerte sans blocage) au début, pour éviter de bloquer l'équipe. Il passera en mode bloquant sur les alertes High après correction des alertes actuelles (en-têtes de sécurité manquants).

## 2. Délais de correction

| Gravité | Délai maximum |
|---|---|
| Critique | 24 heures |
| Haute | 7 jours |
| Moyenne | 30 jours |
| Basse | Prochain cycle de travail |

## 3. Gestion des exceptions

Une exception est autorisée seulement si le risque est compris et accepté. Elle doit avoir :
- une raison écrite,
- un responsable,
- une date d'expiration (maximum 90 jours).

On ignore au niveau le plus précis possible (une ligne ou une règle, jamais tout un outil) :
- Bandit : commentaire `# nosec Bxxx` avec la raison.
- Trivy : fichier `.trivyignore` avec la CVE et un commentaire.
- Checkov : `skip` ciblé avec la raison.
- Gitleaks : fichier `.gitleaksignore` (empreinte exacte du faux positif).

Toute exception passe par une pull request et est relue.

## 4. Gestion des faux positifs

1. Vérifier à la main que l'alerte est bien fausse.
2. Documenter pourquoi (dans le code ou le fichier d'exception).
3. Ignorer seulement cette alerte, pas la règle entière.
4. Revoir les exceptions chaque mois et les supprimer si elles ne servent plus.
5. Suivre le taux de faux positifs comme métrique.

## 5. Protection de la chaîne elle-même

- Branche `main` protégée : pull request obligatoire et 7 contrôles verts (ruleset `protect-main`).
- Permissions minimales du jeton : `contents: read` par défaut, droits d'écriture seulement dans le job de publication.
- Versions des actions fixées (pas de `latest` ni `main`), mises à jour par Dependabot chaque semaine.
- Pas de clé statique : la signature utilise l'identité OIDC de GitHub (Cosign sans clé).
- Seule une image qui a passé tous les contrôles est publiée et signée, uniquement depuis `main`.
- SBOM CycloneDX généré à chaque exécution.

## 6. Suivi

Les rapports (SBOM, rapport ZAP) sont gardés comme artefacts de chaque exécution. Indicateurs suivis : nombre de vulnérabilités par gravité, temps de correction, durée du pipeline, taux de faux positifs.
