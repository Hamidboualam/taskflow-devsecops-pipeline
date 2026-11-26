# TaskFlow DevSecOps Pipeline

Pipeline DevSecOps complet : CI/CD GitHub Actions, scans de securite (SAST, SCA, DAST), Docker, Kubernetes, Terraform et Ansible.

L'application deployee, **TaskFlow**, est un gestionnaire de taches (Flask + SQLite).

## Stack
- App : Python Flask, SQLite
- Conteneur : Docker
- Orchestration : Kubernetes (Kind, puis K3s)
- CI/CD : GitHub Actions
- Securite : Gitleaks, Semgrep, Trivy, Checkov, Kubescape, OWASP ZAP
- Infra / Automation : Terraform, Ansible

## Lancer l'app en local
```bash
cd app
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Puis ouvrir http://127.0.0.1:5000

## Lancer les tests
```bash
cd app
pytest
```

## API
| Methode | Route | Description |
|---|---|---|
| GET | /health | Etat de l'app |
| GET | /api/tasks | Liste des taches |
| POST | /api/tasks | Creer une tache `{"title": "..."}` |
| PATCH | /api/tasks/<id> | Cocher / decocher une tache |
| DELETE | /api/tasks/<id> | Supprimer une tache |
