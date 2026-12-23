# Opens a draft with the card, or only the card. Nothing here can merge.
set -eu
if [ -s responder/proposal.diff ]; then
  git apply --include='connectors/*' responder/proposal.diff
fi
python responder/card.py --branch "$BRANCH"
title=$(head -1 responder/card.md | cut -c3-)
if git diff --quiet -- connectors; then
  gh issue create --title "$title" --body-file responder/card.md
  exit
fi
git config user.name "first responder"
git config user.email "first-responder@brindle-stays.example"
git commit -qm "Proposal for a broken build" -- connectors
git push -q origin "HEAD:first-response/$SHA"
gh pr create --draft --base "$BRANCH" --head "first-response/$SHA" \
  --title "$title" --body-file responder/card.md
