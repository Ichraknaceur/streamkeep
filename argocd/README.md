# ArgoCD — GitOps Setup

## Prerequisites
- ArgoCD installed in your GKE cluster
- `kubectl` configured for your cluster

## Install ArgoCD
```bash
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
```

## Deploy Applications

```bash
# Dev — auto-syncs from develop branch
kubectl apply -f argocd/application-dev.yaml

# Staging — auto-syncs from main branch
kubectl apply -f argocd/application-staging.yaml

# Prod — manual sync required
kubectl apply -f argocd/application-prod.yaml
```

## Access ArgoCD UI
```bash
kubectl port-forward svc/argocd-server -n argocd 8080:443
# Get initial password:
kubectl get secret argocd-initial-admin-secret -n argocd -o jsonpath="{.data.password}" | base64 -d
```

## GitOps Flow
1. Push to `develop` → ArgoCD auto-deploys to `streamkeep-dev`
2. Merge to `main` → ArgoCD auto-deploys to `streamkeep-staging`
3. Tag release → manually sync `streamkeep-prod` in ArgoCD UI
