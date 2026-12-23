# Opens a draft with the card, or only the card. Nothing here can merge.
set -eu
if [ -s responder/proposal.diff ]; then
  git apply --include='connectors/*' responder/proposal.diff
fi
python responder/card.py --branch "$BRANCH"
title=$(head -1 responder/card.md | cut -c3-)
branch="first-response/$SHA"

if ! git diff --quiet -- connectors; then
  git config user.name "first responder"
  git config user.email "first-responder@brindle-stays.example"
  git commit -qm "Proposal for a broken build" -- connectors
  git push -q origin "HEAD:$branch"
  if gh pr create --draft --base "$BRANCH" --head "$branch" \
      --title "$title" --body-file responder/card.md; then exit; fi
  # Many organizations don't let a workflow open one: then a person does, with a click.
  echo "Open the draft: https://github.com/$GH_REPO/compare/$BRANCH...$branch?expand=1" \
    >> responder/card.md
fi
gh issue create --title "$title" --body-file responder/card.md
