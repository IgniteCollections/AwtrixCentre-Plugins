# AwtrixCentre Plugins

[AwtrixCentre](https://github.com/IgniteCollections/AwtrixCentre) V0.4 reads the public [catalog](catalog.json). Install from the local plugin market and bind your own entities. Refreshing never installs or upgrades a plugin automatically.

## Contribute

1. Copy an example into plugins/your-id/plugin.json and add its entry to index.json. Follow [the schema](plugin.schema.json) and [plugin guide](https://github.com/IgniteCollections/AwtrixCentre/blob/main/docs/plugins.md). Use status available for community plugins.
2. Keep the ID and source unchanged on upgrades. Increase the three-part version. Never include credentials, home-specific values, code or remote URLs. HTTP bindings require local approval.
3. Run `python3 registry.py --build` and submit a pull request including catalog.json. Maintainers review compatibility and content before merging. Built-in adapters require a matching app release.

The initial shared catalog adds a pressure sensor for hPa and raises humidity data validity from 180 to 240 seconds in 0.1.1.
