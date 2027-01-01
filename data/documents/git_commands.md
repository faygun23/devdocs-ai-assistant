# Git Command Reference

## Branch Management
git checkout -b feature/new-feature
git branch -d branch-name
git push origin --delete branch-name

## Undo Changes
git reset --soft HEAD~1  # Undo last commit, keep changes
git reset --hard HEAD~1  # Undo last commit, discard changes
git revert commit-hash   # Create new commit that undoes

## Merge Conflicts
git merge --abort
git mergetool
