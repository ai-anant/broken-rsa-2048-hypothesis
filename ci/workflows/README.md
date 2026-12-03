# Workflow drop

These files are ready to move into `.github/workflows/`. The automation token that maintains
this repository has no `workflow` scope, so it cannot commit there directly.

```bash
mv ci/workflows/ca-analysis.yml .github/workflows/ca-analysis.yml
mv ci/workflows/pages.yml .github/workflows/pages.yml
git add -A
git commit -m "ci: upgrade actions to current majors and pin to commit SHAs"
git push
```

Both files target the same actions at the same SHAs: checkout v7.0.1, setup-python v7.1.0,
configure-pages v6.0.0, upload-pages-artifact v5.0.0, deploy-pages v5.0.1, upload-artifact
v7.0.2. All six run on Node 24.

If you edit an action here, resolve the tag to a commit and keep the `# vX.Y.Z` comment:

```bash
gh api repos/actions/checkout/git/ref/tags/v7.0.1 --jq .object.sha
```
