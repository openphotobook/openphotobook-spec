# OpenPhotobook website deployment

The static website lives in `site/` and has no build dependencies or tracking. It links to the specification repository and labels the FlipForge support recipient.

## Local verification

Run the repository validation gates and `python -m http.server --directory site 8000`. Open the local page and check keyboard navigation, narrow layouts and external links.

## GitHub Pages

The `OpenPhotobook website` workflow is manually triggered. Before running it, verify repository visibility, GitHub Pages availability and the intended public audience. In Settings → Pages select GitHub Actions. Run the workflow from the reviewed main commit only after approving publication. The workflow uploads only `site/`.

Verify the published page, the specification links and the FlipForge recipient. If the deployment is faulty, restore the previous Pages deployment or disable Pages in repository settings. No deployment is triggered by a merge.
