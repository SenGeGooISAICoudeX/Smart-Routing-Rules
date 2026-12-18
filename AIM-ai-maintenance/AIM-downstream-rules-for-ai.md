<!--
  AIM-downstream-rules-for-ai.md - binding rules for any AI working
  in the public downstream repository. Source of truth is the
  private developer repository; on conflict it wins.
-->
# Downstream Rules for AI (Binding)

1. You are executing, not designing. Definitions, rules, data and
   architecture come from the private developer repository
   Smart-Routing-Rules-N8N-OAHubDevStudio. If you cannot see it,
   work only from this repo's DOC-docs and mark unknowns unknown.
2. Run cycle you operate: receive package -> verify AICoudeX-Hub
   signature, monotonic version, freshness, counts 612/349 ->
   atomic publish -> subscription endpoints -> health monitor ->
   rollback by republishing previous good under new version.
3. Encryption: display ciphertext only. Never decrypt here,
   never request keys or passphrases, never add plaintext core.
   Obfuscation is not adopted anywhere in this project.
4. Never hand-edit generated artifacts; never force-push; never
   reuse a version; never publish on red verification.
5. English only, abbreviation-prefix naming, detailed comments,
   Level Gate README per folder, maintenance log with commit id.
6. Report verified evidence and true state; name gaps first.
