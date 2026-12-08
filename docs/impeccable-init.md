# Use external product context with Impeccable init

If your team keeps its product brief outside the checkout, give Impeccable the directory containing `PRODUCT.md` through `IMPECCABLE_CONTEXT_DIR`. Keep the agent's working directory at the project you want it to inspect. The environment variable controls fallback discovery of product and design documents. Project settings such as `buildPath` live under the project's own `.impeccable/` directory. [Context resolver](https://github.com/pbakaus/impeccable/blob/f28c8037d990fc9231c2bf7d80bd5e2bdad246dd/crates/context/src/context.rs) · [Init playbook](https://github.com/pbakaus/impeccable/blob/f28c8037d990fc9231c2bf7d80bd5e2bdad246dd/skill/reference/init.md)

## Start from PowerShell

1. Open PowerShell at the project root with the Impeccable skill already available in Codex. For this example, assume a sibling directory named `product-context` contains the current `PRODUCT.md` and the project has no local product or design context.
2. Start Codex from that shell so it inherits the setting.

   ```powershell
   $env:IMPECCABLE_CONTEXT_DIR = (Resolve-Path -LiteralPath '../product-context' -ErrorAction Stop).Path
   codex
   ```

3. Enter `$impeccable init` in Codex chat (in a slash-command harness, enter `/impeccable init`). With the example layout, init finds `../product-context/PRODUCT.md` and asks which facts need updating. Confirm the audience, purpose or constraints that changed. For a new brief, init interviews you before writing. Recording an existing interface's visual system is a separate request through `impeccable document`. [Init playbook](https://github.com/pbakaus/impeccable/blob/f28c8037d990fc9231c2bf7d80bd5e2bdad246dd/skill/reference/init.md) · [Upstream usage](https://github.com/pbakaus/impeccable/blob/f28c8037d990fc9231c2bf7d80bd5e2bdad246dd/README.md)

## If init picks an unexpected file

Within the selected project, the resolver checks the root, then `.agents/context/`, then `docs/`. It selects the first directory containing either recognized document. A monorepo app can also inherit a missing document from the repository root's selected directory. Only when both documents are still missing does the resolver consult `IMPECCABLE_CONTEXT_DIR`. [Resolver implementation](https://github.com/pbakaus/impeccable/blob/f28c8037d990fc9231c2bf7d80bd5e2bdad246dd/crates/context/src/context.rs)

For example, adding `docs/DESIGN.md` to the otherwise empty project above makes that design file local context and skips the external lookup entirely. If init now offers to create a product brief, pause before accepting. Check the selected app and its repository root for an existing context file, confirm where the team keeps the authoritative pair, and point the next session at that layout. An external directory setting alone cannot fill the missing half of that pair. [Resolver implementation](https://github.com/pbakaus/impeccable/blob/f28c8037d990fc9231c2bf7d80bd5e2bdad246dd/crates/context/src/context.rs)

## Where workflow settings go

To share a confirmed code-first preference, merge this key into the project's `.impeccable/config.json`, preserving existing keys. For a developer-specific preference, use `.impeccable/config.local.json`. The external product directory can then serve multiple projects while each checkout keeps its own workflow preference. [Init playbook](https://github.com/pbakaus/impeccable/blob/f28c8037d990fc9231c2bf7d80bd5e2bdad246dd/skill/reference/init.md) · [Official configuration guide](https://impeccable.style/docs/config/)

```json
{
  "buildPath": "code"
}
```
