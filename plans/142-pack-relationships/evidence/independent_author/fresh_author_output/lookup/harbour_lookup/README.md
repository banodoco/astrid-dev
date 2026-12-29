# Harbour Lookup

This starter uses the `standalone` authoring route and declares the `action` role(s).

This standalone pack owns its small public implementation. Add only the role folders you use; supporting references, templates, and assets stay beside their owner.

Start with the [workflow authoring guide](../../../../../home/ec2-user/pk7/agent/docs/packs/workflow-authoring.md#start-here); it shows when a ready
template alone is enough and when a build hook is needed. Inspect an extension
point's contract with `python3 -m astrid.core.pack.cli inspect <pack> --point <point>`.

Run the static author check from this directory:

```bash
python3 -m astrid.core.pack.cli validate .
```

The authored guide is [docs/SKILL.md](docs/SKILL.md). It links to the supporting
[reference](docs/references/guide.md) and [input template](docs/templates/input.json).
