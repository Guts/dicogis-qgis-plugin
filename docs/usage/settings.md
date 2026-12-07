# Settings

The settings used by the plugin are integrated into QGIS `Settings` > ![QGIS mActionOptions](https://docs.qgis.org/3.44/en/_images/mActionOptions.png) `Options...` menu:

![QGIS - General settings panel](https://docs.qgis.org/3.44/en/_images/options_general.png)

----

## Environment variables

Most of parameters can be defined via environment variables. This allows plugin configuration to be managed directly by the IT Department or tools like [QGIS Deployment Toolbelt (QDT)](https://qgis-deployment.github.io/qgis-deployment-toolbelt-cli/jobs/environment_variables.html). It offers different scopes:

- for every QGIS profiles on a computer (requires admin access level)
- for every QGIS profiles in an user session
- in a specific QGIS profile: see `Preferences` > `System` and `Environment variables` panel (see the [relevant section in the official documentation](https://docs.qgis.org/3.44/en/docs/user_manual/introduction/qgis_configuration.html#system-settings))
- during a QGIS session only once: set it in the command line when launching QGIS, for example: `QGIS_DICOGIS_DEBUG_MODE=true qgis` or `env QGIS_DICOGIS_DEBUG_MODE=true qgis` depending on your system.

For example, in a classic Linux system, to enable the debug mode for every QGIS profile in your user session, you can add the following lines to your `.bashrc`, `.zshrc`, or `.profile` file:

```sh
export QGIS_DICOGIS_DEBUG_MODE="true"
```

On Windows, it's even more simple, there is a GUI to set environment variables to both system (admin) and user scopes. Find it through your start menu.

The following table lists the available parameters with their associated environment variable and default value:

| Parameter         | Environment variable                         | Default value                |
| :---------------- | :------------------------------------------: | :--------------------------: |
| Enable debug mode | `QGIS_DICOGIS_DEBUG_MODE` | `False` |
| Embedded packages on `sys.path`: `append`, `prepend` or `off` | `QGIS_DICOGIS_EMBEDDED_LIBS` | `append` |

The settings of DicoGIS itself (`DICOGIS_*` environment variables, `options.ini`) apply inside QGIS as in the standalone application: see [the DicoGIS documentation](https://guts.github.io/DicoGIS/). In debug mode, DicoGIS's debug logs go to the `DicoGIS` tab of the messages panel.
