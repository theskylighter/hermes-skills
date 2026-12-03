# One-Click GitHub Commit Workflow

## Prerequisites
- GitHub CLI (`gh`) installed and authenticated
- Git configured with GitHub token or SSH

## Step-by-Step Process
1. **Create feature branch**
   ```bash
gh api repos/:owner/:repo/branches/main --jq '.protection.enabled' || true
# If protected, create branch
gh api repos/:owner/:repo/git/refs --method POST \
  --field ref="refs/heads/feature/readme-update" \
  --field sha=$(gh api repos/:owner/:repo/commits/main --jq '.sha')
```

2. **Commit README to branch**
   ```bash
cd /path/to/repo
# If README already exists, backup first
cp README.md README.md.backup
# Commit new README
git add README.md
git commit -m "Auto-generate README with screenshots and video"
```

3. **Push and create PR**
   ```bash
git push origin feature/readme-update
gh pr create --title "Auto-generate README with screenshots" \
  --body "This PR auto-generates a professional README with embedded screenshots and optional video demo."
```

4. **Review and merge**
   - Add reviewers if needed
   - Resolve any conflicts
   - Merge via GitHub UI or CLI

## Alternative: Direct commit to main
```bash
gh api repos/:owner/:repo/contents/README.md \
  --method PUT \
  --field path="README.md" \
  --field message="Auto-generate README" \
  --field content=$(cat README.md)
```

## Best Practices
- Always use feature branch for README updates
- Run `gh pr status` to track PR progress
- Use `gh pr view --json title,body,reviews` to check status