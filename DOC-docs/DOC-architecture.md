<!--
  DOC-architecture.md - two-repository architecture, public view.
  Canonical full design: private DOC-downstream-public-repo-plan.
-->
# Architecture

Private DevStudio (brain: UP/CORE/MIS/N8N/DOWN/MGMT/AIM/DOC/
GHW/TPL) compiles and gates; this public repository (DIST
hand) receives through one-way G-PUB, verifies with its own
N8N, publishes static artifacts, monitors health, rolls back
on red. No development sources, no upstream pull, no build
workflows here. Old Step1/Step2 pull-build workflows were
removed from this node: Step2 run #1 failed against the new
scripts, proving the public side must not be a second brain.
